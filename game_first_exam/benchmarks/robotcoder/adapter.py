from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import LEVELS
from runtime_files import validate
from spectator import draw

ACTIONS = {'left': '<', 'right': '>', 'go': '_', 'take': ',', 'drop': '.'}


ACTIONS.update({f"repeat{i}": str(i) for i in range(2, 10)})
ACTIONS["end"] = ")"


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.level = LEVELS[self.family]
        self.steps = 0
        self.ran = False
        self.program = ""
        self.history = state_hash([self.family, instance["seed"]])
        self.page = validate(Path(os.environ.get("ROBOTCODER_PATH", "/opt/robotcoder")))
        self._start()

    def _start(self):
        self.proc = subprocess.Popen(
            ["node", str(Path(__file__).with_name("robot.cjs")), str(self.page), str(self.level)],
            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self.state = json.loads(self.proc.stdout.readline())
        except Exception:
            self.close()
            raise

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": [*ACTIONS, "run"]}}

    def success(self):
        return self.ran and self.state["won"]

    def observe(self):
        return deepcopy({**self.state, "program": self.program, "ran": self.ran})

    def step(self, action):
        if (type(action) is not str or action not in (*ACTIONS, "run")
                or self.ran or self.steps >= self.limit):
            raise ValueError("Invalid instruction or closed episode")
        if action == "run":
            print(self.program, file=self.proc.stdin, flush=True)
            self.state = json.loads(self.proc.stdout.readline())
            self.ran = True
        else:
            self.program += ACTIONS[action]
        self.steps += 1
        self.history = state_hash([self.history, action])
        return Transition(int(self.success()), self.ran)

    def metrics(self):
        return {"family": self.family, "win": int(self.success()), "ran": self.ran,
                "length": len(self.program), "executed": self.state["executed"],
                "crashed": self.state["error"] is not None, "grid": list(self.state["grid"])}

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
