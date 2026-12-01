"""Client for one Clean Up online seat."""
import argparse
import base64
import json
import os
from pathlib import Path
import socket
import time


class SeatClient:
    def __init__(self, directory=Path("/peer")):
        self.socket_path = directory / "seat.sock"
        self.terminal_path = directory / "terminal.json"
        self.connected = False

    def request(self, body):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
            peer.settimeout(5)
            peer.connect(str(self.socket_path))
            peer.sendall(json.dumps(body).encode() + b"\n")
            with peer.makefile("rb") as stream:
                line = stream.readline(65536)
                if not line:
                    raise ConnectionError("Clean Up simulator disconnected")
                response = json.loads(line)
        self.connected = True
        if "error" in response:
            raise ValueError(response["error"])
        return response

    def _terminal(self):
        try:
            return json.loads(self.terminal_path.read_bytes())
        except FileNotFoundError:
            return None

    def observe(self):
        deadline = time.monotonic() + int(os.environ.get("CLEAN_UP_STARTUP_TIMEOUT", "1800"))
        while True:
            terminal = self._terminal()
            if terminal is not None:
                return terminal
            try:
                view = self.request({"op": "observe"})
            except (FileNotFoundError, ConnectionError) as exc:
                terminal = self._terminal()
                if terminal is not None:
                    return terminal
                if self.connected or self.socket_path.is_socket():
                    raise ConnectionError("Clean Up simulator disconnected") from exc
                view = {"ready": False}
            if view["ready"]:
                return view
            if time.monotonic() >= deadline:
                raise TimeoutError("Clean Up simulator did not become ready")
            time.sleep(.15)

    def submit(self, action, expected_step):
        return self.request({"op": "submit", "step": expected_step, "action": action})

    def step(self, action, expected_step):
        try:
            self.submit(action, expected_step)
        except (FileNotFoundError, ConnectionError, ValueError):
            terminal = self._terminal()
            if terminal is not None:
                return terminal
            raise
        while True:
            view = self.observe()
            if view["done"] or view["step"] > expected_step:
                return view
            time.sleep(.04)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="observe")
    parser.add_argument("--image", type=Path, default=Path("/app/output/view.png"))
    args = parser.parse_args()
    client = SeatClient()
    view = client.observe()
    if args.action != "observe" and not view["done"]:
        view = client.step(args.action, view["step"])
    png = view["observation"].pop("image_png_base64")
    args.image.write_bytes(base64.b64decode(png))
    print(json.dumps(view))


if __name__ == "__main__":
    main()
