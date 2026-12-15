"""Recompute the achievement fraction from the isolated simulator's counters."""
import math

from instance_schema import landing_score


def validate_metrics(final, instance):
    m = final["metrics"]
    for field in ("main_burns", "side_burns", "fuel_used", "win"):
        if type(m[field]) is not int or m[field] < 0:
            raise ValueError("Invalid integer metric: " + field)
    if m["main_burns"] + m["side_burns"] > final["steps"] or m["fuel_used"] != 10 * m["main_burns"] + m["side_burns"]:
        raise ValueError("Inconsistent fuel accounting")
    for key in ("offset", "score", "last_reward", "landing_score", "approach_speed", "approach_tilt"):
        if key.startswith("approach_") and m[key] is None:
            continue
        if type(m[key]) not in (int, float) or not math.isfinite(m[key]) or (key.startswith("approach_") and m[key] < 0):
            raise ValueError("Invalid metric: " + key)
    if (m["approach_speed"] is None) != (m["approach_tilt"] is None):
        raise ValueError("Incomplete contact telemetry")
    if final["terminated"] and m["last_reward"] not in (-100, 100):
        raise ValueError("Invalid native terminal reward")
    score = landing_score(instance["family"], final["terminated"], m)
    if (m["score"] != final["return"] or m["landing_score"] != score or
            final["success"] != (score == 1) or m["win"] != int(score == 1)):
        raise ValueError("Inconsistent landing result")
