"""Expose controller submission to the Harbor agent on its private trial network."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import socket

from submit import MAX_SOURCE_BYTES, SECONDS


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/ready":
            self.send_error(404)
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ale-attempts")

    def do_POST(self):
        if self.path != "/submit":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_SOURCE_BYTES:
                raise ValueError("controller.py must be 1 byte to 1 MiB")
            source = self.rfile.read(size)
            if len(source) != size:
                raise ValueError("incomplete controller source")
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
                connection.settimeout(SECONDS + 60)
                connection.connect("/data/attempt.sock")
                connection.sendall(source)
                connection.shutdown(socket.SHUT_WR)
                with connection.makefile("rb") as stream:
                    response = stream.read()
        except (OSError, ValueError) as error:
            response = json.dumps({"error": str(error)}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def setup(self):
        self.request.settimeout(10)
        super().setup()


if __name__ == "__main__":
    if not Path("/data/attempt.sock").is_socket():
        raise SystemExit("Run this task with the Game Exam ALE attempts plugin")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
