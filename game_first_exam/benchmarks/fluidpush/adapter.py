from copy import deepcopy
import json
import sys
import math
import os
from pathlib import Path
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import TARGETS, CHECKS, qualifies, failed, next_checkpoint
from runtime_files import validate
from spectator import draw

ACTIONS = ["wait"]+[f"{x},{y}" for x in range(-7, 8) for y in range(-7, 8) if 0 < x*x+y*y <= 64]


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.level = TARGETS[self.family][0]
        self.steps = 0
        self.samples = []
        self.history = state_hash([self.family, instance["seed"]])
        self.page = validate(Path(os.environ.get("FLUIDPUSH_PATH", "/opt/fluidpush")))
        self._start()

    def _start(self):
        self.proc = subprocess.Popen(
            [os.environ.get("FLUIDPUSH_PYTHON", sys.executable), str(Path(__file__).with_name("flow.py")), str(self.page), str(self.level)],
            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self._read()
        except Exception:
            self.close()
            raise

    def _read(self):
        self.state = s = json.loads(self.proc.stdout.readline())
        s["goal"] = [128+108.8*j for j in s["goal"]]
        s["count"] = len(s["pixels"])
        s["gap"] = round(min((math.dist(q, s["goal"]) for q in s["pixels"]), default=400))
        s["center"] = [round(sum(q[i] for q in s["pixels"])/max(1, s["count"])) for i in (0, 1)]

    def _summary(self):
        summary = {k: self.state[k] for k in ("count", "gap", "end", "won", "center")}
        if self.family in CHECKS:
            summary["samples"] = self.samples
        return summary

    def _failed(self):
        return failed(self._summary(), self.family)

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def success(self):
        return qualifies(self._summary(), self.family)

    def observe(self):
        status = "WIN" if self.success() else ("LOSS" if self.state["end"] or self._failed() else "PLAY")
        observation = {**self.state, "status": status}
        if self.family in CHECKS:
            observation["next_checkpoint"] = next_checkpoint(self.family, self.steps) if status == "PLAY" else None
        return deepcopy(observation)

    def step(self, action):
        if (type(action) is not str or action not in ACTIONS or self.success()
                or self.steps >= self.limit or self.state["end"] or self._failed()):
            raise ValueError("Invalid input or closed episode")
        x, y = self.state["center"]
        dx, dy = (0, 0) if action == "wait" else map(int, action.split(","))
        print(json.dumps([x-3*dx, y-3*dy, dx, dy, 8]), file=self.proc.stdin, flush=True)
        self._read()
        self.steps += 1
        if self.family in CHECKS:
            s = self.state
            self.samples.append([s["gap"], s["count"], *s["center"]])
        self.history = state_hash([self.history, action])
        return Transition(int(self.success()), self.success() or self.state["end"] or self._failed())

    def metrics(self):
        return deepcopy({"family": self.family, "win": int(self.success()),
                         **self._summary()})

    def fingerprint(self):
        return state_hash([self.history, self.steps, self.level, self.state])

    def frame(self):
        return draw(self.observe(), self.family, self.steps, self.limit)

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()
