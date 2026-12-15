"""Validate every native settlement in one unassisted Pro free skate."""

from math import isclose, isfinite

TARGETS = {
    "kickoff": {"total": 2400, "best": 2000},
    "medley": {"total": 38000, "best": 30000},
    "rotation": {"total": 115000, "best": 90000},
    "transfer": {"total": 275000, "best": 225000},
    "coastline": {"total": 450000, "best": 375000},
}


def performance(m, family):
    target = TARGETS[family]
    return (0.65 * min(1, m["total"] / target["total"])
            + 0.35 * min(1, m["best"] / target["best"]))


def check_line(line, value, ticks):
    if type(line) is not list or len(line) > ticks:
        raise ValueError("Invalid native combo")
    total = duration = 0
    for entry in line:
        if type(entry) is not list or len(entry) != 4:
            raise ValueError("Missing trick fields")
        name, points, feature, t = entry
        if (type(name) is not str or not name or type(points) is not int or points <= 0
                or type(t) is not int or t < 0):
            raise ValueError("Invalid trick entry")
        if name in {"50-50 Grind", "Coping 50-50", "Boardslide", "Ledge Slide"}:
            rate = 120 if "50-50" in name else 170
            if (type(feature) is not str or not feature or t < 1
                    or abs(points - 50 - rate * max(0.6, t / 120)) > 0.501):
                raise ValueError("Inconsistent grind award")
        elif feature is not None:
            raise ValueError("Unexpected grind site")
        elif name == "Manual":
            if t < 42 or abs(points - 20 - t * 80 / 120) > 0.501:
                raise ValueError("Inconsistent manual award")
        elif t or points > 2500:
            raise ValueError("Invalid landing award")
        duration += t
        total += points
    if duration > ticks or value != total * len(line):
        raise ValueError("Inconsistent combo time or multiplier")
    return duration


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or m["controls"] != "pro"
            or m["mode"] not in ("ride", "air", "grind", "bail")):
        raise ValueError("Unexpected exam or rider state")
    for key in ("ticks", "total", "pending", "banked", "best", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid native counter")
    if type(m["speed"]) not in (float, int) or not isfinite(m["speed"]) or m["speed"] < 0:
        raise ValueError("Invalid riding speed")
    fall = m["mode"] == "bail"
    ticks = m["ticks"]
    if not 0 <= 18 * final["steps"] - ticks <= (17 if fall else 0):
        raise ValueError("Unexpected physics clock")
    banks = m["banks"]
    previous = total = best = 0
    if not isinstance(banks, list) or len(banks) > ticks // 138:
        raise ValueError("Invalid bank history")
    for bank in banks:
        when, value, awards = bank["ticks"], bank["value"], bank["awards"]
        if (type(when) is not int or not previous < when <= ticks
                or type(value) is not int or value <= 0
                or check_line(awards, value, when - previous) + 138 > when - previous):
            raise ValueError("Invalid banked combo")
        total += value
        best = max(best, value)
        previous = when
    check_line(m["line"], m["pending"], ticks - previous)
    if (m["last"] != (banks[-1]["awards"] if banks else [])
            or m["banked"] != (banks[-1]["value"] if banks else 0)
            or total != m["total"] or best != m["best"] or (fall and m["pending"])):
        raise ValueError("Inconsistent settled scores")
    score = performance(m, family)
    won = score == 1
    if (m["performance"] != score or m["win"] != int(won) or final["success"] != won
            or not isclose(final["return"], score, rel_tol=0, abs_tol=1e-10)
            or final["terminated"] != fall or final["truncated"]):
        raise ValueError("Inconsistent skatepark result")
