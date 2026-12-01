"""Trusted online seat endpoints. Every socket is bound to exactly one seat."""
import json
import socketserver
import threading
import time

from match_profile import ACTIONS
from wire import ControllerFailure


class SeatRequest(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(2)
        try:
            request = json.loads(self.rfile.readline(4096))
            answer = self.server.dispatch(request)
            self.wfile.write(json.dumps(answer, allow_nan=False).encode() + b"\n")
        except (OSError, ValueError):
            return


class Online:
    def __init__(self, count, evidence, settings):
        self.count = count
        self.evidence = evidence
        self.settings = settings
        self.changed = threading.Condition()
        self.tick = 0
        self.views = None
        self.connected = set()
        self.submissions = {}
        self.last = {}
        self.reason = None
        self.deadline = None
        self.tick_deadline = None

    def listen(self, stack, base):
        for seat in range(self.count):
            path = base / str(seat) / "seat.sock"
            endpoint = stack.enter_context(socketserver.UnixStreamServer(str(path), SeatRequest))
            path.chmod(0o666)
            endpoint.dispatch = lambda request, seat=seat: self.dispatch(seat, request)
            thread = threading.Thread(target=endpoint.serve_forever, kwargs={"poll_interval": .1}, daemon=True)
            thread.start()
            stack.callback(endpoint.shutdown)

    def dispatch(self, seat, request):
        with self.changed:
            if request == {"op": "observe"}:
                if self.views is None:
                    return {"ready": False}
                self.connected.add(seat)
                self.changed.notify_all()
                if self.reason is None and self.deadline is None:
                    return {"ready": False}
                return self._view(seat)
            if not isinstance(request, dict) or set(request) != {"op", "step", "action"} or request["op"] != "submit":
                return {"error": "expected observe or submit"}
            tick, action = request["step"], request["action"]
            if type(tick) is not int or action not in ACTIONS:
                return {"error": "invalid step or action"}
            if self.last.get(seat) == (tick, action):
                return {"accepted": True}
            if (self.reason is not None or self.deadline is None or
                    tick != self.tick or seat in self.submissions):
                return {"error": "seat not ready, episode closed, or step already submitted"}
            if time.monotonic() >= min(self.deadline, self.tick_deadline):
                return {"error": "decision window expired"}
            self.last[seat] = (tick, action)
            self.submissions[seat] = ACTIONS.index(action)
            self.changed.notify_all()
            return {"accepted": True}

    def _view(self, seat):
        return {"ready": True, "step": self.tick, "done": self.reason is not None,
                "reason": self.reason, "pending": seat in self.submissions,
                "decision_timeout_s": self.settings["tick_timeout_s"],
                "observation": self.views[seat]}

    def _wait(self, filled, deadline, timeout_reason):
        while len(filled) < self.count:
            missing = [seat for seat in range(self.count) if seat not in filled]
            for seat in missing:
                marker = self.evidence / f"seat-{seat}.ended"
                if marker.is_file():
                    raise ControllerFailure(seat, marker.read_text())
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                seat = missing[0] if len(missing) == 1 and timeout_reason != "match_timeout" else None
                raise ControllerFailure(seat, timeout_reason, missing)
            self.changed.wait(min(.25, remaining))

    def ready(self, views):
        self.update(0, views)
        with self.changed:
            self._wait(self.connected, time.monotonic() + self.settings["connect_timeout_s"], "connect_timeout")
            self.deadline = time.monotonic() + self.settings["match_timeout_s"]
            self.tick_deadline = time.monotonic() + self.settings["tick_timeout_s"]

    def update(self, tick, views):
        with self.changed:
            self.tick = tick
            self.views = [json.loads(view) for view in views]
            self.submissions.clear()
            self.tick_deadline = time.monotonic() + self.settings["tick_timeout_s"]

    def actions(self):
        with self.changed:
            self._wait(self.submissions, min(self.deadline, self.tick_deadline),
                       "match_timeout" if self.deadline <= self.tick_deadline else "action_timeout")
            return [self.submissions[seat] for seat in range(self.count)]

    def finish(self, base, tick, views, reason):
        with self.changed:
            self.update(tick, views)
            self.reason = reason
            for seat in range(self.count):
                target = base / str(seat) / "terminal.json"
                temporary = target.with_suffix(".tmp")
                temporary.write_text(json.dumps(self._view(seat), allow_nan=False))
                temporary.replace(target)
