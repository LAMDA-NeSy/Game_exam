"""Controller-side process. Submitted Python is never imported by sim or verifier."""
import errno
import json
import runpy
import socket
import sys
import time

from wire import ACTION, MAX_VIEW


def main(disconnect_before=None):
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as peer:
        deadline = time.monotonic() + 90
        while True:
            try:
                peer.connect("/peer/seat.sock")
                break
            except OSError as exc:
                if exc.errno not in {errno.ENOENT, errno.ECONNREFUSED} or time.monotonic() >= deadline:
                    raise
                time.sleep(.05)
        act = runpy.run_path("/submission/controller.py")["act"]
        while True:
            try:
                packet = peer.recv(MAX_VIEW + 1)
            except ConnectionResetError:
                return  # Sim may stop while another controller's reply is still queued.
            if not packet:
                return
            if len(packet) > MAX_VIEW:
                raise ValueError("oversize observation")
            view = json.loads(packet)
            tick, action_count = view["tick"], len(view["actions"])
            if tick == disconnect_before:
                return
            result = act(view)
            action = result if type(result) is int and 0 <= result < action_count else 255
            reply = ACTION.pack(tick, action)
            try:
                sent = peer.send(reply)
            except (BrokenPipeError, ConnectionResetError):
                return
            if sent != len(reply):
                raise OSError("short action packet")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) == 2 else None)
