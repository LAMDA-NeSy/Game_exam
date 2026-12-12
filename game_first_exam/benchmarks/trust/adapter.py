"""Round decisions or a single, immutable history policy across simultaneous matches."""
import json
import subprocess
from pathlib import Path

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import SCENARIOS, meets_goal
from spectator import draw

ACTIONS = {"cooperate": "C", "cheat": "D"}


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.rounds, self.memory, self.fixtures = SCENARIOS[self.family]
        self.matches = [{"score": 0, "rival_score": 0, "mutual": 0, "history": []}
                        for _ in self.fixtures]
        self.tick = self.played = 0
        self.policy = {}
        self.status = "PLAY"
        opponents = [f["opponent"] for f in self.fixtures]
        self.proc = subprocess.Popen(["node", str(Path(__file__).with_name("engine.cjs")), *opponents],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def keys(self):
        return ["".join(m["history"][-self.memory:]) or "start" for m in self.matches]

    def next_key(self):
        if not self.memory or self.played == self.rounds:
            return None
        return next((key for key in self.keys() if key not in self.policy), None)

    def play_round(self, choices):
        turn = self.played + 1
        commands = [[action, turn in f["flip_you"], turn in f["flip_rival"]]
                    for action, f in zip(choices, self.fixtures, strict=True)]
        self.proc.stdin.write(json.dumps(commands) + "\n")
        self.proc.stdin.flush()
        result = self.proc.stdout.readline()
        if not result:
            raise RuntimeError("PD.js stopped before reporting round outcomes")
        for match, (pair, score, rival) in zip(self.matches, json.loads(result), strict=True):
            match["history"].append(pair)
            match["score"] += score
            match["rival_score"] += rival
            match["mutual"] += int(pair == "CC")
        self.played = turn

    def step(self, action):
        if self.status != "PLAY":
            raise ValueError("Match series already finished")
        choice = ACTIONS[action]
        if self.memory:
            self.policy[self.next_key()] = choice
            while self.played < self.rounds and self.next_key() is None:
                self.play_round([self.policy[key] for key in self.keys()])
        else:
            self.play_round([choice])
        self.tick += 1
        if self.played == self.rounds:
            self.status = "WIN" if meets_goal(self.family, self.matches) else "LOSS"
        return Transition(int(self.success()), self.played == self.rounds)

    def observe(self):
        return {"family": self.family, "tick": self.tick, "status": self.status,
                "rounds": self.rounds, "completed_rounds": self.played, "memory": self.memory,
                "next_key": self.next_key(), "policy": self.policy.copy(),
                "matches": [{**f, **m, "history": m["history"].copy(),
                             "flip_you": f["flip_you"].copy(), "flip_rival": f["flip_rival"].copy()}
                            for f, m in zip(self.fixtures, self.matches)]}

    def metrics(self):
        return {"family": self.family, "tick": self.tick, "status": self.status,
                "win": int(self.success()), "completed_rounds": self.played,
                "policy": self.policy.copy(),
                "matches": [{**m, "history": m["history"].copy()} for m in self.matches]}

    def success(self):
        return self.status == "WIN"

    def fingerprint(self):
        return state_hash(self.observe())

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
