"""Check native session status and partial recovery against the frozen generator."""
import math

TARGETS = {44: 1, 33: 2, 23: 3, 61: 3, 747: 4, 90: 5, 66: 6, 9: 5, 459: 7, 968: 9}


def validate_metrics(final, instance):
    m = final["metrics"]
    count, goal = m["collected"], TARGETS[instance["seed"]]
    if m["family"] != instance["family"] or m["tick"] != final["steps"] or m["target"] != goal:
        raise ValueError("Mission mismatch")
    if any(type(m[k]) is not int for k in ("target", "collected", "tick", "frames", "oxygen", "win")):
        raise ValueError("Invalid counters")
    if not 0 <= count <= goal or not m["tick"] <= m["frames"] <= 20 * m["tick"] or m["oxygen"] < 0:
        raise ValueError("Impossible ledger")
    win = m["outcome"] == "won"
    # The native scene processes pickups before the oxygen clock. Its 60 Hz
    # accumulator ticks every 121 frames, with 15 starting units, an extra
    # tick to expire at zero and three more ticks per oxygen bubble.
    expiry = (m["outcome"] == "lost" and m["oxygen"] == 0 and m["frames"] >= 16 * 121
              and (m["frames"] - 16 * 121) % (3 * 121) == 0)
    if m["outcome"] not in ("won", "lost", "active") or (win != (count == goal) and not expiry):
        raise ValueError("Invalid mission outcome")
    if m["win"] != int(win) or final["success"] != win or final["truncated"] or (
        final["terminated"] != (m["outcome"] != "active")
    ):
        raise ValueError("Invalid mission verdict")
    score = 1.0 if win else count / (2 * goal)
    if m["recovery"] != score or not math.isclose(final["return"], score, rel_tol=0, abs_tol=1e-12):
        raise ValueError("Recovery score mismatch")
