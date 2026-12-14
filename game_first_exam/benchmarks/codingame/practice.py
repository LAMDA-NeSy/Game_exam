"""Expose one practice seat and a public score over local Unix sockets."""
from contextlib import contextmanager
import hashlib
import time
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import threading

WIRE = Path("/practice-wire")


@contextmanager
def listener(path):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.bind(str(path))
        sock.listen(1)
        try:
            yield sock
        finally:
            path.unlink(missing_ok=True)


def relay(source, destination):
    try:
        while data := source.recv(65536):
            destination.sendall(data)
    except OSError:
        pass
    finally:
        try:
            destination.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def attach(referee, player):
    try:
        peer, _ = referee.accept()
    except OSError:
        return
    with peer:
        writer = threading.Thread(target=relay, args=(player, peer), daemon=True)
        writer.start()
        relay(peer, player)


def play(control, config):
    from match import ROOT, native

    exam = config["id"]
    with tempfile.TemporaryDirectory(prefix="codingame-practice-") as tmp:
        directory = Path(tmp)
        with listener(directory / "seat.sock") as referee, listener(WIRE / "player.sock") as waiting:
            referee.settimeout(5)
            waiting.settimeout(5)
            control.sendall(b"ready\n")
            player, _ = waiting.accept()
            with player:
                bridge = threading.Thread(target=attach, args=(referee, player), daemon=True)
                bridge.start()
                command = f"python3 -I -u {ROOT}/seat.py proxy {directory}"
                result = native(config, exam, "practice", 0, ("submission", *config["styles"]), directory, command)
                log=Path("/practice-evidence")
                log.mkdir(exist_ok=True)
                with (log/"sessions.jsonl").open("a") as records:
                    record={"exam":exam,"finished_ns":time.time_ns(),"native_sha256":hashlib.sha256((directory/"game.json").read_bytes()).hexdigest(),"views":result["views"],"scores":result["scores"]}
                    records.write(json.dumps(record)+"\n")
                return {key: result[key] for key in ("scores", "points", "submission_seat")}


def serve():
    from match import ROOT, load

    config = load(ROOT / "exam.json")
    with listener(WIRE / "control.sock") as server:
        while True:
            control, _ = server.accept()
            with control, control.makefile("rb") as request:
                control.settimeout(10)
                try:
                    if request.readline(16) != b"start\n":
                        continue
                    result = play(control, config)
                    control.sendall(json.dumps(result).encode() + b"\n")
                except (OSError, KeyError, ValueError, subprocess.SubprocessError):
                    try:
                        control.sendall(b'{"error":"Practice match failed"}\n')
                    except OSError:
                        pass


if __name__ == "__main__":
    serve()
