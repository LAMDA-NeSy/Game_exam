"""One native PRISMHORN wave and its shop per independent episode."""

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

HOST = Path(__file__).with_name("valley.mjs")
DIRECTIONS = ["up", "down", "left", "right", "upleft", "upright", "downleft", "downright"]
MOVES = ["wait"] + DIRECTIONS + ["tap" + name for name in DIRECTIONS]
ACTIONS = [move + width + flare for move in MOVES
           for width in ("", "+narrow", "+wide") for flare in ("", "+flare")] + list("123456")


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.steps = 0
        self.awards = []
        self.history = state_hash([self.family, instance["seed"]])
        root = Path(os.environ.get("PRISMHORN_PATH", "/opt/prismhorn")).resolve()
        validate(root)
        self.proc = subprocess.Popen(["node", str(HOST), str(root), str(instance["seed"])],
                                     text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self._receive()
        except Exception:
            self.close()
            raise

    def _receive(self):
        self.state = json.loads(self.proc.stdout.readline())
        if self.state["screen"] not in ("play", "prism"):
            raise ValueError("Unexpected native screen")
        self.state["upgrades"] = self.state.get("shop", {}).pop("upgrades", {})

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def success(self):
        return qualifies(self.state, self.family)

    def observe(self):
        return deepcopy({**self.state, "target": TARGETS[self.family],
                         "status": "WIN" if self.success() else self.state["screen"].upper()})

    def step(self, action):
        if action not in ACTIONS or self.success() or self.steps >= self.limit:
            raise ValueError("Unknown PRISMHORN input or closed run")
        before = self.state
        self.proc.stdin.write(json.dumps(action) + "\n")
        self.proc.stdin.flush()
        self._receive()
        self.steps += 1
        self.history = state_hash([self.history, action])
        if before["screen"] == "play" and self.state["light"] != before["light"]:
            delta = [self.state[key] - before[key] for key in ("popped", "killed", "light")]
            self.awards.append([self.steps, *delta])
        won = self.success()
        return Transition(int(won), won)

    def metrics(self):
        fields = ("ticks", "screen", "wave", "flare_ticks", "vigour", "popped", "killed",
                  "light", "bands", "upgrades")
        return deepcopy({"family": self.family, "win": int(self.success()), "awards": self.awards,
                         **{key: self.state[key] for key in fields}})

    def fingerprint(self):
        return state_hash([self.history, self.steps, self.state, self.awards])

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
