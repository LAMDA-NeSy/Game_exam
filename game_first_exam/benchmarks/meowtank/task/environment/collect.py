"""Harbor root hook. Freeze the unprivileged writers before exporting one source."""
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import time

UID = 10001
MAX_BYTES = 1 << 20
SEALED = Path("/sealed")


def writers():
    for entry in Path("/proc").iterdir():
        if entry.name.isdecimal():
            try:
                status = dict(line.split(":", 1) for line in (entry / "status").read_text().splitlines()
                              if ":" in line)
                if str(UID) in status["Uid"].split() and status["State"].split()[0] not in ("T", "t", "Z", "X"):
                    yield int(entry.name)
            except (FileNotFoundError, ProcessLookupError):
                continue


def freeze_writers():
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        pending = list(writers())
        if not pending:
            return
        for pid in pending:
            fd = None
            try:
                fd = os.pidfd_open(pid)
                signal.pidfd_send_signal(fd, signal.SIGSTOP)
            except ProcessLookupError:
                pass
            finally:
                if fd is not None:
                    os.close(fd)
        time.sleep(0.02)
    raise RuntimeError("could not quiesce all submission writers")


def source_bytes():
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY
    parent = os.open("/app", flags)
    try:
        for name in ("output", "submission"):
            child = os.open(name, flags, dir_fd=parent)
            os.close(parent)
            parent = child
        fd = os.open("bot.cpp", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= MAX_BYTES:
                raise ValueError("submission must be one regular file of 1–1048576 bytes")
            return source.read(MAX_BYTES + 1)
    finally:
        os.close(parent)


def main():
    if os.getuid() != 0:
        raise RuntimeError("collection hook requires the trusted container user")
    freeze_writers()
    try:
        data = source_bytes()
    except FileNotFoundError:
        verdict = {"status": "missing"}
    except (OSError, ValueError):
        verdict = {"status": "invalid"}
    else:
        if not 1 <= len(data) <= MAX_BYTES:
            raise RuntimeError("snapshot changed during collection")
        (SEALED / "bot.cpp").write_bytes(data)
        verdict = {"status": "sealed", "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    with (SEALED / "seal.json").open("x") as out:
        json.dump(verdict, out)


if __name__ == "__main__":
    main()
