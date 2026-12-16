"""Recompute the acceptance windows from the sealed native flight report."""
import math

from events import MISSIONS

OUTCOMES = {"flying", "mission_complete", "orbit_achieved", "target_reached", "escaped",
            "crash", "fuel_exhausted", "suborbital", "aborted"}


def validate_metrics(final, instance):
    m = final["metrics"]
    mission, checks = MISSIONS[instance["family"]]
    t = m["telemetry"]
    if (m["family"] != instance["family"] or t["mission"] != mission or m["tick"] != final["steps"]
            or t["outcome"] not in OUTCOMES or not 1 <= t["stage"] <= t["stages"]):
        raise ValueError("Flight mismatch")
    numbers = [m["peak"], t["seconds"], t["speed"], t["mass"], t["fuel"], t["altitude"], t["cost"], t["budget"]]
    numbers.extend(t[k] for k in ("periapsis", "apoapsis") if t[k] is not None)
    if any(type(x) not in (float, int) or not math.isfinite(x) for x in numbers):
        raise ValueError("Invalid telemetry")
    if (m["peak"] < max(0, t["altitude"]) or t["fuel"] < 0 or t["cost"] > t["budget"]
            or t["mass"] <= 0 or t["speed"] < 0 or not 0 <= t["seconds"] <= final["steps"] * 801):
        raise ValueError("Impossible flight")
    ended = t["outcome"] != "flying"
    if final["terminated"] != ended or final["truncated"] or (ended and final["steps"] == 0):
        raise ValueError("Native termination mismatch")
    score = 0.1 if checks and m["peak"] >= 100_000 else 0.0
    if t["outcome"] == "mission_complete":
        if m["peak"] < 100_000:
            raise ValueError("Mission success below the launch milestone")
        misses = 0
        for key, (minimum, maximum) in checks.items():
            if t[key] is None or t[key] < minimum or (maximum is not None and t[key] > maximum):
                misses += 1
        score = (1.0, 0.6, 0.3)[misses]
    if (m["flight_score"] != score or final["success"] != (score == 1) or m["win"] != int(score == 1)
            or not math.isclose(final["return"], score, abs_tol=1e-12, rel_tol=0)):
        raise ValueError("Invalid flight score")
