"""Verify the sealed downhill run independently of the snowboard simulation."""

from math import isclose

TARGETS = {
    "landing": {"distance": 3000, "points": 36000},
    "ridge": {"distance": 3750, "points": 40000},
    "forest": {"distance": 3950, "points": 53500},
    "summit": {"distance": 4200, "points": 61000},
    "traverse": {"distance": 5000, "points": 64000},
}


def performance(m, family):
    target = TARGETS[family]
    return (0.45 * min(1, m["distance"] / target["distance"])
            + 0.55 * min(1, m["points"] / target["points"]))


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    steps = final["steps"]
    if m["family"] != family or m["mode"] != "board":
        raise ValueError("Course or equipment mismatch")
    for key in ("over", "grounded", "crashed"):
        if type(m[key]) is not bool:
            raise ValueError("Expected boolean telemetry")
    for key in ("ticks", "distance", "hp", "coins", "best", "points", "tricks", "crashes", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid counters")
    if not 0 <= steps*9 - m["ticks"] <= (8 if m["over"] else 0):
        raise ValueError("Capture clock mismatch")
    if (m["hp"] > 100 or m["crashes"] > steps or (m["crashed"] and not m["crashes"])
            or (m["over"] and (m["hp"] or not m["crashed"]))
            or (not m["crashes"] and m["hp"] != 100)):
        raise ValueError("Invalid fall or health history")
    if (m["distance"] > 20*steps or m["coins"] > 10*steps
            or m["best"] > m["tricks"] or bool(m["best"]) != bool(m["tricks"])
            or m["points"] != m["distance"] + m["tricks"] + 10*m["coins"]):
        raise ValueError("Invalid distance or score decomposition")
    score = performance(m, family)
    won = score == 1
    if (m["performance"] != score or m["win"] != int(won) or final["success"] != won
            or not isclose(final["return"], score, rel_tol=0, abs_tol=1e-10)
            or final["terminated"] != m["over"] or final["truncated"]):
        raise ValueError("Invalid run result")
