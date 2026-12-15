"""Compute achievement from the final simulator evidence, also in isolation."""

import math

TRUE_END = "纯净版-TE（生命）"


def outcome(m):
    if any(type(m[k]) is not int for k in ("hp", "atk", "def")):
        raise ValueError("Invalid hero evidence")
    reached = m["floor"] == "MT50" and m["ending"] == TRUE_END
    if reached and m["hp"] > 0:
        return "WIN"
    if m["ending"] is not None or m["hp"] <= 0:
        return "LOSS"
    return "PLAY"


def score(m):
    high = m["highest"]
    if (type(high) is not int or not 1 <= high <= 50
            or m["floor"] not in {f"MT{i}" for i in range(high + 1)}):
        raise ValueError("Invalid floor history")
    return 0.8 * ((high - 1) / 49) + 0.2 * (outcome(m) == "WIN")


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["tick"] != final["steps"] or m["family"] != instance["family"]:
        raise ValueError("Episode identity or timing mismatch")
    expected = outcome(m)
    won = expected == "WIN"
    if (m["status"] != expected or final["terminated"] != (expected != "PLAY")
            or final["truncated"] or m["win"] != int(won) or final["success"] != won
            or (not m["tick"] and m["highest"] != 1) or m["score"] != score(m)
            or not math.isclose(final["return"], score(m), abs_tol=1e-10)):
        raise ValueError("Tower outcome and reported score disagree")
