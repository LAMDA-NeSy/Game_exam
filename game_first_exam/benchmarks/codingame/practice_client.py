"""Run a practice bot against the public CodinGame socket client."""
import json
from pathlib import Path
import socket
import subprocess
import sys

WIRE = Path("/practice-wire")
BOT_ENV = {"PATH": "/usr/local/bin:/usr/bin:/bin"}


def connect(path):
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        sock.connect(str(path))
    except OSError:
        sock.close()
        raise
    return sock


def client(path):
    source = Path(path).resolve(strict=True)
    with connect(WIRE / "control.sock") as control, control.makefile("rb") as responses:
        control.settimeout(75)
        control.sendall(b"start\n")
        if responses.readline(256) != b"ready\n":
            raise RuntimeError("Practice service did not start a match")
        with connect(WIRE / "player.sock") as player, subprocess.Popen(
            [sys.executable, "-I", "-u", str(source)], stdin=player, stdout=player,
            env=BOT_ENV,
        ) as bot:
            player.close()
            try:
                result = json.loads(responses.readline(4096))
            finally:
                if bot.poll() is None:
                    try:
                        bot.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        bot.kill()
        if "error" in result:
            raise RuntimeError(result["error"])
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    client(sys.argv[1])
