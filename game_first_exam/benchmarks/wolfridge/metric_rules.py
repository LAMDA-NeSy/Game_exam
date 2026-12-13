"""Verify the sealed run independently of the snowboard simulation."""

# Minimum distance, health, coins, best individual trick and total points.
LEVELS = {
    "landing": (350, 1, 0, 200, 0),
    "ridge": (650, 50, 8, 400, 3200),
    "forest": (1300, 60, 15, 900, 12000),
    "summit": (1950, 75, 17, 1600, 22000),
    "traverse": (2600, 100, 18, 2000, 34000),
}
TARGETS = {family: dict(zip(("distance", "hp", "coins", "best", "points"), values))
           for family, values in LEVELS.items()}


def qualifies(m, family):
    return (not m["over"] and not m["crashed"] and m["grounded"]
            and (family != "traverse" or m["crashes"] == 0)
            and all(m[k] >= threshold for k, threshold in TARGETS[family].items()))


def lost(m, family):
    return m["over"] or (family == "traverse" and m["crashes"] > 0)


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
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or lost(m, family)) or final["truncated"]):
        raise ValueError("Invalid result")
