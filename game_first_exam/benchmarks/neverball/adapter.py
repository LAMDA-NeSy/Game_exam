"""Single-run adapter for the original Neverball server, using its fixed camera."""
from hashlib import sha256
import json
import math
from pathlib import Path
import os
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from spectator import Course

HERE = Path(__file__).resolve().parent
ACTIONS = [f"{x} {z}" for x in range(-4, 5) for z in range(-4, 5)]
STATUS = ("PLAY", "TIME", "GOAL", "FALL")


def prism(vertices):
    """Project the vertical-sided collision solids in these five static levels."""
    points = {(round(x, 5), round(z, 5)) for x, _, z in vertices}
    heights = {y for _, y, _ in vertices}
    if len(heights) != 2 or len(points) * 2 != len(vertices):
        raise ValueError("Unsupported solid")
    cx, cz = (sum(axis) / len(points) for axis in zip(*points))
    return [min(heights), max(heights),
            sorted(points, key=lambda v: math.atan2(v[1] - cz, v[0] - cx))]


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.steps = 0
        self.digest = sha256((HERE / "source.tar.gz").read_bytes()).hexdigest()
        engine = Path(os.environ.get("NEVERBALL_BIN", "/opt/neverball/neverball"))
        self.proc = subprocess.Popen([engine, engine.with_name(self.family + ".sol")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            self.layout = self.read()
            self.layout["blocks"] = [prism(block) for block in self.layout["blocks"]]
            self.state = self.read()
            self.course = Course(self.family, self.layout)
            self.recent = [self.state["position"]]
        except Exception:
            self.close()
            raise

    def read(self):
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError(f"Neverball stopped with code {self.proc.wait()}")
        return json.loads(line)

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}, "course": self.layout}

    def observe(self):
        s = self.state
        return {k: s[k] for k in ("ticks", "elapsed", "position", "velocity", "radius", "tilt",
                                  "coins", "items")} | {"open": bool(s["open"]), "status": STATUS[s["status"]]}

    def step(self, action):
        if self.state["status"] or action not in ACTIONS:
            raise ValueError("Invalid joystick input or closed level")
        self.proc.stdin.write(action + "\n")
        self.proc.stdin.flush()
        self.state = self.read()
        self.steps += 1
        self.recent = self.recent[-12:] + [self.state["position"]]
        return Transition(int(self.success()), bool(self.state["status"]))

    def success(self):
        return STATUS[self.state["status"]] == "GOAL"

    def metrics(self):
        s = self.state
        return {"family": self.family, "win": int(self.success()), "decisions": self.steps,
                "status": STATUS[s["status"]], "ticks": s["ticks"], "elapsed": s["elapsed"],
                "coins": s["coins"], "open": bool(s["open"]), "position": s["position"],
                "remaining_value": sum(item[1] for item in s["items"])}

    def fingerprint(self):
        return state_hash([self.family, self.digest, self.steps, self.state])

    def frame(self):
        return self.course.draw(self.observe(), self.recent)

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()
