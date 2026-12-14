from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import TARGETS, qualifies
from runtime_files import validate
from spectator import draw

ACTIONS = [f"sail{i}" for i in range(9)] + [
    f"{good}:{qty}" for good in ("Wheat", "Cotton", "Tools", "Spices", "Gold") for qty in (99, -99)]


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.level, self.count, self.goal, self.destination, _, _ = TARGETS[self.family]
        self.steps = 0
        self.visited = {0}
        self.history = state_hash([self.family, instance["seed"]])
        self.page = validate(Path(os.environ.get("SAILS_PATH", "/opt/sails")))
        self._start()

    def _start(self):
        self.proc = subprocess.Popen(
            ["node", str(Path(__file__).with_name("market.cjs")), str(self.page), str(self.level), str(self.count)],
            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self.state = json.loads(self.proc.stdout.readline())
        except Exception:
            self.close()
            raise

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def success(self):
        return qualifies(self.observe(), self.family)

    def observe(self):
        return deepcopy({**self.state, "goal": self.goal, "visited": sorted(self.visited),
                         "destination": self.destination})

    def step(self, action):
        if (type(action) is not str or action not in ACTIONS or self.success()
                or self.steps >= self.limit):
            raise ValueError("Invalid order or closed episode")
        print(action, file=self.proc.stdin, flush=True)
        self.state = json.loads(self.proc.stdout.readline())
        self.visited.add(self.state["port"])
        self.steps += 1
        self.history = state_hash([self.history, action])
        return Transition(int(self.success()), self.success())

    def metrics(self):
        return {"family": self.family, "win": int(self.success()),
                "port": self.state["port"], "visited": sorted(self.visited),
                "cash": self.state["cash"], "hold": dict(self.state["hold"])}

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
