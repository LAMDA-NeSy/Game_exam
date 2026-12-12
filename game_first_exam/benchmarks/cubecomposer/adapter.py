"""Run Cube Composer's compiled transformers in an isolated Node process."""
import json
import subprocess
from pathlib import Path

from contracts import Capabilities, Transition
from encoding import state_hash
from spectator import draw

HERE = Path(__file__).resolve().parent
ACTIONS = json.loads((HERE / "actions.json").read_text())


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.levels = json.loads((HERE / "levels.json").read_text())[self.family]
        self.tick = 0
        self.completed = []
        self.load_level()
        self.proc = subprocess.Popen(
            ["node", str(HERE / "engine.cjs")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )

    def load_level(self):
        self.board = self.levels[len(self.completed)]
        self.history = [self.board["initial"]]
        self.program = []

    def spec(self):
        return {
            "adapter_version": "1.0.0",
            "capabilities": Capabilities(False, "enum").to_dict(),
            "action_schema": {"type": "string", "enum": [*ACTIONS, "undo"]},
        }

    def observe(self):
        return {
            "level": min(len(self.completed) + 1, len(self.levels)),
            "levels": len(self.levels),
            "cleared": len(self.completed),
            "initial": self.board["initial"],
            "target": self.board["target"],
            "current": self.history[-1],
            "available": {k: ACTIONS[k] for k in self.board["actions"]},
            "program": self.program.copy(),
            "tick": self.tick,
            "status": "WIN" if self.success() else "PLAY",
        }

    def step(self, action):
        self.tick += 1
        if action == "undo" and self.program:
            self.program.pop()
            self.history.pop()
        elif action in self.board["actions"]:
            print(json.dumps([action, self.history[-1]]), file=self.proc.stdin, flush=True)
            walls = json.loads(self.proc.stdout.readline())
            if all(len(col) <= 16 for wall in walls for col in wall):
                self.history.append(walls)
                self.program.append(action)
        if self.history[-1] == self.board["target"]:
            self.completed.append([self.tick, state_hash(self.history[-1])])
            if not self.success():
                self.load_level()
        return Transition(int(self.success()), self.success())

    def success(self):
        return len(self.completed) == len(self.levels)

    def metrics(self):
        return {"win": int(self.success()), "family": self.family, "tick": self.tick,
                "cleared": len(self.completed), "checkpoints": self.completed.copy()}

    def fingerprint(self):
        return state_hash([self.family, self.levels, self.observe(), self.completed])

    def frame(self):
        return draw(self.observe())

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        self.proc.stdout.close()
