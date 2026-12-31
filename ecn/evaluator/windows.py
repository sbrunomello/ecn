"""Windows development resource limits. Attach before sending learner input."""

import ctypes as ct
import os
import msvcrt
from contextlib import contextmanager
from time import monotonic, process_time
from .budget import check
from ctypes import wintypes as wt

from .budget import LIMITS

kernel = ct.WinDLL("kernel32", use_last_error=True)
psapi = ct.WinDLL("psapi", use_last_error=True)
size = ct.c_size_t
handle = wt.HANDLE
pointer = ct.c_void_p
dword = wt.DWORD
ticks = ct.c_int64


class Basic(ct.Structure):
    _fields_ = [
        ("process_time", ticks),
        ("job_time", ticks),
        ("flags", dword),
        ("min_ws", size),
        ("max_ws", size),
        ("active", dword),
        ("affinity", size),
        ("priority", dword),
        ("scheduling", dword),
    ]


class Extended(ct.Structure):
    _fields_ = [
        ("basic", Basic),
        ("io", ct.c_uint64 * 6),
        ("process_memory", size),
        ("job_memory", size),
        ("peak_process", size),
        ("peak_job", size),
    ]


class Memory(ct.Structure):
    _fields_ = [
        ("cb", dword),
        ("faults", dword),
        ("peak", size),
        ("current", size),
        ("rest", size * 6),
    ]


def api(library, name, args, result=wt.BOOL):
    function = getattr(library, name)
    function.argtypes = args
    function.restype = result
    return function


create = api(kernel, "CreateJobObjectW", [pointer, wt.LPCWSTR], handle)
configure = api(kernel, "SetInformationJobObject", [handle, dword, pointer, dword])
assign = api(kernel, "AssignProcessToJobObject", [handle, handle])
close = api(kernel, "CloseHandle", [handle])
affinity = api(kernel, "GetProcessAffinityMask", [handle, pointer, pointer])
times = api(kernel, "GetProcessTimes", [handle, pointer, pointer, pointer, pointer])
memory = api(psapi, "GetProcessMemoryInfo", [handle, pointer, dword])
current = api(kernel, "GetCurrentProcess", [], handle)
available = api(kernel, "GlobalMemoryStatusEx", [pointer])
set_mask = api(kernel, "SetProcessAffinityMask", [handle, size])
volume_path = api(kernel, "GetVolumePathNameW", [wt.LPCWSTR, wt.LPWSTR, dword])
volume_name = api(
    kernel, "GetVolumeNameForVolumeMountPointW", [wt.LPCWSTR, wt.LPWSTR, dword]
)
open_volume = api(
    kernel,
    "CreateFileW",
    [wt.LPCWSTR, dword, dword, pointer, dword, dword, handle],
    handle,
)
device_control = api(
    kernel,
    "DeviceIoControl",
    [handle, dword, pointer, dword, pointer, dword, pointer, pointer],
)


class DiskExtent(ct.Structure):
    _fields_ = [("disk", dword), ("offset", ticks), ("length", ticks)]


class VolumeExtents(ct.Structure):
    _fields_ = [("count", dword), ("entries", DiskExtent * 64)]


def write_through(path, mode):
    """A synchronous, unbuffered Python stream with FILE_FLAG_WRITE_THROUGH."""
    if mode not in ("xb", "ab", "x+b"):
        raise ValueError("invalid durable file mode")
    access = 0x40000000 | (0x80000000 if "+" in mode else 0)
    disposition = 4 if mode == "ab" else 1
    file = open_volume(str(path), access, 1, None, disposition, 0x80000000, None)
    if file == pointer(-1).value:
        raise ct.WinError(ct.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(file, os.O_BINARY)
    except BaseException:
        checked(close(file))
        raise
    stream = os.fdopen(fd, "r+b" if "+" in mode else "wb", buffering=0)
    stream.write_through = True
    if mode == "ab":
        stream.seek(0, os.SEEK_END)
    return stream


def disk_numbers(path):
    """Read volume placement metadata without opening any disk for data access."""
    mount = ct.create_unicode_buffer(32768)
    name = ct.create_unicode_buffer(128)
    checked(volume_path(str(path.resolve(strict=True)), mount, len(mount)))
    checked(volume_name(mount.value, name, len(name)))
    volume = open_volume(name.value.rstrip("\\"), 0, 7, None, 3, 0, None)
    if volume == pointer(-1).value:
        raise ct.WinError(ct.get_last_error())
    try:
        result = VolumeExtents()
        length = dword()
        checked(
            device_control(
                volume,
                0x00560000,
                None,
                0,
                ct.byref(result),
                ct.sizeof(result),
                ct.byref(length),
                None,
            )
        )
        if not 1 <= result.count <= len(result.entries):
            raise ValueError("invalid volume extent count")
        return {entry.disk for entry in result.entries[: result.count]}
    finally:
        checked(close(volume))


class MemoryStatus(ct.Structure):
    _fields_ = [
        ("length", dword),
        ("load", dword),
        ("total", ct.c_uint64),
        ("free", ct.c_uint64),
        ("rest", ct.c_uint64 * 5),
    ]


def host_resources():
    stats = MemoryStatus()
    stats.length = ct.sizeof(stats)
    checked(available(ct.byref(stats)))
    return dict(logical_cpus=mask(current()).bit_count(), available_bytes=stats.free)


def checked(value):
    if not value:
        raise ct.WinError(ct.get_last_error())
    return value


def mask(process):
    allowed, system = size(), size()
    checked(affinity(process, ct.byref(allowed), ct.byref(system)))
    return allowed.value


def peak_rss(process):
    stats = Memory()
    stats.cb = ct.sizeof(stats)
    checked(memory(process, ct.byref(stats), stats.cb))
    return stats.peak


@contextmanager
def supervisor_limits():
    process = current()
    previous = mask(process)
    first = previous & -previous
    remainder = previous ^ first
    if not remainder:
        raise ValueError("two CPUs required")
    checked(set_mask(process, first))
    try:
        yield remainder & -remainder
    finally:
        checked(set_mask(process, previous))


def supervisor_usage(start, cpu):
    usage = dict(
        supervisor_rss=peak_rss(current()),
        supervisor_cpu=process_time() - cpu,
        job_wall=monotonic() - start,
    )
    check(**usage)
    return usage


class Job:
    def __init__(self, process):
        self.process = int(process._handle)
        self.job = checked(create(None, None))
        try:
            limits = Extended()
            allowed = mask(self.process)
            limits.basic.affinity = allowed & -allowed
            limits.basic.active = 1
            # Active process, affinity, process commit limit and kill on close.
            limits.basic.flags = 0x8 | 0x10 | 0x100 | 0x2000
            limits.process_memory = LIMITS["learner_rss"]
            checked(configure(self.job, 9, ct.byref(limits), ct.sizeof(limits)))
            checked(assign(self.job, self.process))
        except BaseException:
            self.close()
            raise

    def resources(self):
        created, exited, system, user = ticks(), ticks(), ticks(), ticks()
        checked(
            times(
                self.process,
                ct.byref(created),
                ct.byref(exited),
                ct.byref(system),
                ct.byref(user),
            )
        )
        return dict(
            learner_rss=peak_rss(self.process),
            learner_cpu=(system.value + user.value) / 1e7,
            cpus=mask(self.process).bit_count(),
        )

    def close(self):
        if self.job:
            checked(close(self.job))
            self.job = None
