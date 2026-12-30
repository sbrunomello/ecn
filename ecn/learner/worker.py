"""Pipe endpoint. Launch only under the external supervisor for experiments."""

import sys

from .kernel import Kernel
from .wire import MAX_LINE


def main():
    kernel = Kernel(*sys.argv[1:])
    while raw := sys.stdin.buffer.readline(MAX_LINE + 1):
        response = kernel.receive(raw)
        if response:
            sys.stdout.buffer.write(response)
            sys.stdout.buffer.flush()
    if not kernel.closed:
        raise ValueError("incomplete episode")


if __name__ == "__main__":
    main()
