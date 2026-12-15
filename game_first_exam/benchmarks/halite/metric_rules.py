"""Recompute the aggregate using only deposits in completed native games."""
import math

from instance_schema import OPENING, PRIMARY, SEED, TARGETS, TURNS


def credit(bank, target):
    return min(1.0, max(0.0, (bank - OPENING) / (target - OPENING)))


def validate_metrics(final, instance):
    m = final["metrics"]
    games = m["matches"]
    complete = len(games) == len(TARGETS)
    if len(games) > len(TARGETS) or final["terminated"] != complete or final["truncated"]:
        raise ValueError("Unexpected league boundary")
    total = 0.0
    ticks = 0
    for i, game in enumerate(games):
        players = 2 if i < 10 else 4
        if (game["seed"], game["target"]) != (SEED + i, TARGETS[i]):
            raise ValueError("Incorrect schedule")
        if len(game["banks"]) != players or len(game["status"]) != players:
            raise ValueError("Incorrect player count")
        if any(s not in ("ACTIVE", "DONE") for s in game["status"]) or game["status"][0] != "DONE":
            raise ValueError("Invalid match boundary")
        if type(game["tick"]) is not int or not 1 <= game["tick"] <= TURNS:
            raise ValueError("Invalid turn count")
        if any(type(b) not in (int, float) or not math.isfinite(b) or b < 0 for b in game["banks"]):
            raise ValueError("Invalid bank")
        bank = game["banks"][0]
        if game["net"] != bank - OPENING or game["score"] != credit(bank, TARGETS[i]):
            raise ValueError("Invalid deposit score")
        total += game["score"]
        ticks += game["tick"]
    partial = m["current_tick"]
    if type(partial) is not int or not 0 <= partial < TURNS or (complete and partial):
        raise ValueError("Invalid unfinished game")
    if ticks + partial != final["steps"]:
        raise ValueError("Invalid step accounting")
    score = total / len(TARGETS)
    if m[PRIMARY] != score or not math.isclose(final["return"], score, abs_tol=1e-12):
        raise ValueError("Inconsistent match aggregate")
    if final["success"] != (score == 1) or m["win"] != int(final["success"]):
        raise ValueError("Inconsistent full-credit flag")
