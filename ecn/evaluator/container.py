"""Transient Windows AppContainer for the pinned CPython learner."""

import ctypes as ct
from ctypes import wintypes as wt
from contextlib import ExitStack
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
import _winapi
from zipfile import ZipFile

from .windows import api, checked, kernel, handle, pointer, dword, size, close, set_mask
from ecn.learner.wire import require

advapi = ct.WinDLL("advapi32", use_last_error=True)
userenv = ct.WinDLL("userenv", use_last_error=True)
create_profile = api(
    userenv,
    "CreateAppContainerProfile",
    [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, pointer, dword, pointer],
    ct.c_long,
)
delete_profile = api(userenv, "DeleteAppContainerProfile", [wt.LPCWSTR], ct.c_long)
free_sid = api(advapi, "FreeSid", [pointer], pointer)
to_string = api(advapi, "ConvertSidToStringSidW", [pointer, pointer])
local_free = api(kernel, "LocalFree", [pointer], pointer)
initialize = api(
    kernel, "InitializeProcThreadAttributeList", [pointer, dword, dword, pointer]
)
update = api(
    kernel,
    "UpdateProcThreadAttribute",
    [pointer, dword, size, pointer, size, pointer, pointer],
)
destroy = api(kernel, "DeleteProcThreadAttributeList", [pointer], None)
resume = api(kernel, "ResumeThread", [handle], dword)
open_token = api(advapi, "OpenProcessToken", [handle, dword, pointer])
query_token = api(
    advapi, "GetTokenInformation", [handle, dword, pointer, dword, pointer]
)
equal_sid = api(advapi, "EqualSid", [pointer, pointer])


def verify_token(process, sid):
    token = handle()
    checked(open_token(process, 8, ct.byref(token)))
    try:

        def query(kind):
            length = dword()
            query_token(token, kind, None, 0, ct.byref(length))
            require(0 < length.value <= 65536, "invalid token information")
            value = ct.create_string_buffer(length.value)
            checked(query_token(token, kind, value, length, ct.byref(length)))
            return value

        require(dword.from_buffer(query(29)).value == 1, "missing AppContainer token")
        require(dword.from_buffer(query(30)).value == 0, "unexpected capability")
        identity = query(31)
        require(equal_sid(pointer.from_buffer(identity), sid), "unexpected identity")
    finally:
        checked(close(token))


class Startup(ct.Structure):
    _fields_ = [
        ("cb", dword),
        ("reserved", pointer),
        ("desktop", pointer),
        ("title", pointer),
        ("coordinates", dword * 7),
        ("flags", dword),
        ("show", wt.WORD),
        ("reserved2", wt.WORD),
        ("data", pointer),
        ("stdin", handle),
        ("stdout", handle),
        ("stderr", handle),
        ("attributes", pointer),
    ]


class ProcessInfo(ct.Structure):
    _fields_ = [("process", handle), ("thread", handle), ("pid", dword), ("tid", dword)]


class Capabilities(ct.Structure):
    _fields_ = [
        ("sid", pointer),
        ("capabilities", pointer),
        ("count", dword),
        ("reserved", dword),
    ]


create = api(
    kernel,
    "CreateProcessW",
    [
        wt.LPCWSTR,
        wt.LPWSTR,
        pointer,
        pointer,
        wt.BOOL,
        dword,
        pointer,
        wt.LPCWSTR,
        pointer,
        pointer,
    ],
)


class Child:
    def __init__(self, info, stdin, stdout):
        self._handle = info.process
        self.thread = info.thread
        self.stdin = stdin
        self.stdout = stdout
        self.returncode = None

    def resume(self):
        if self.thread:
            if resume(self.thread) == 0xFFFFFFFF:
                raise ct.WinError(ct.get_last_error())
            checked(close(self.thread))
            self.thread = None

    def kill(self):
        if self.poll() is None:
            try:
                _winapi.TerminateProcess(self._handle, 1)
            except PermissionError:
                if self.wait(5) is None:
                    raise

    def poll(self):
        if (
            self.returncode is None
            and _winapi.WaitForSingleObject(self._handle, 0) == 0
        ):
            self.returncode = _winapi.GetExitCodeProcess(self._handle)
        return self.returncode

    def wait(self, timeout=None):
        limit = _winapi.INFINITE if timeout is None else int(timeout * 1000)
        if _winapi.WaitForSingleObject(self._handle, limit) != 0:
            raise TimeoutError("restricted worker deadline")
        return self.poll()

    def communicate(self, data, timeout):
        self.stdin.write(data)
        self.stdin.close()
        self.wait(timeout)
        return self.stdout.read(), None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.kill()
        self.wait()
        self.stdin.close()
        self.stdout.close()
        if self.thread:
            checked(close(self.thread))
            self.thread = None
        if self._handle:
            checked(close(self._handle))
            self._handle = None


def spawn(runtime, sid):
    exe = runtime / "python.exe"
    cmd = ct.create_unicode_buffer(
        subprocess.list2cmdline(
            [str(exe), "-I", "-S", "-B", str(runtime / "worker.pyz")]
        )
    )
    values = {
        name: os.environ[name]
        for name in (
            "SystemRoot",
            "WINDIR",
            "USERPROFILE",
            "LOCALAPPDATA",
            "APPDATA",
            "TEMP",
            "TMP",
        )
    }
    env = ct.create_unicode_buffer(
        "\0".join(f"{key}={values[key]}" for key in sorted(values, key=str.upper))
        + "\0\0"
    )
    with ExitStack() as stack:
        pin, cin = os.pipe()
        cout, pout = os.pipe()
        err = os.open(os.devnull, os.O_WRONLY)
        for fd in (pin, pout, err):
            stack.callback(os.close, fd)
            os.set_inheritable(fd, True)
        stdin, stdout = os.fdopen(cin, "wb"), os.fdopen(cout, "rb")
        streams = (handle * 3)(*[msvcrt.get_osfhandle(fd) for fd in (pin, pout, err)])
        caps = Capabilities(sid, None, 0, 0)
        length = size()
        initialize(None, 2, 0, ct.byref(length))
        buffer = ct.create_string_buffer(length.value)
        checked(initialize(buffer, 2, 0, ct.byref(length)))
        stack.callback(destroy, buffer)
        checked(
            update(
                buffer, 0, 0x20002, ct.byref(streams), ct.sizeof(streams), None, None
            )
        )
        checked(update(buffer, 0, 0x20009, ct.byref(caps), ct.sizeof(caps), None, None))
        setup = Startup(
            cb=ct.sizeof(Startup),
            flags=0x100,
            stdin=streams[0],
            stdout=streams[1],
            stderr=streams[2],
            attributes=ct.addressof(buffer),
        )
        info = ProcessInfo()
        # Extended startup info, Unicode environment, no console, suspended.
        try:
            checked(
                create(
                    str(exe),
                    cmd,
                    None,
                    None,
                    True,
                    0x08080404,
                    env,
                    str(runtime),
                    ct.byref(setup),
                    ct.byref(info),
                )
            )
        except BaseException:
            stdin.close()
            stdout.close()
            raise
        child = Child(info, stdin, stdout)
        try:
            verify_token(info.process, sid)
        except BaseException:
            child.__exit__()
            raise
        return child


class AppContainer:
    def __init__(self, cpu=None):
        self.cpu = cpu

    def __enter__(self):
        require(sys.version_info[:3] == (3, 14, 6), "unlocked runtime")
        self.sid = pointer()
        self.name = "ECN." + uuid4().hex
        require(
            create_profile(
                self.name,
                "ECN test",
                "Temporary conformance",
                None,
                0,
                ct.byref(self.sid),
            )
            == 0,
            "AppContainer profile",
        )
        self.tmp = TemporaryDirectory(prefix="ecn-isolated-")
        self.runtime = Path(self.tmp.name)
        try:
            source = Path(sys.executable).parent
            for name in (
                "python.exe",
                "python3.dll",
                "python314.dll",
                "vcruntime140.dll",
                "vcruntime140_1.dll",
            ):
                shutil.copyfile(source / name, self.runtime / name)
            lib = source / "Lib"
            with ZipFile(self.runtime / "python314.zip", "x") as archive:
                for file in sorted(lib.rglob("*.py")):
                    name = file.relative_to(lib)
                    if name.parts[0] not in (
                        "site-packages",
                        "test",
                        "idlelib",
                        "tkinter",
                        "turtledemo",
                        "ensurepip",
                        "venv",
                    ):
                        archive.write(file, name.as_posix())
            (self.runtime / "python314._pth").write_text(
                "python314.zip\n.\n", encoding="ascii"
            )
            text = wt.LPWSTR()
            checked(to_string(self.sid, ct.byref(text)))
            try:
                grant = "*" + text.value + ":(OI)(CI)(RX)"
                subprocess.run(
                    [
                        str(Path(os.environ["SystemRoot"]) / "System32" / "icacls.exe"),
                        str(self.runtime),
                        "/grant",
                        grant,
                    ],
                    check=True,
                    capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            finally:
                local_free(text)
            return self
        except BaseException:
            self.__exit__()
            raise

    def __call__(self, path):
        target = self.runtime / "worker.pyz"
        if not target.exists() or target.read_bytes() != path.read_bytes():
            shutil.copyfile(path, target)
        child = spawn(self.runtime, self.sid)
        if self.cpu:
            try:
                checked(set_mask(child._handle, self.cpu))
            except BaseException:
                child.__exit__()
                raise
        return child

    def __exit__(self, *_):
        free_sid(self.sid)
        try:
            self.tmp.cleanup()
        finally:
            require(delete_profile(self.name) == 0, "AppContainer cleanup")
