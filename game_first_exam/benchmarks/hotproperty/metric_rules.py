"""Reconcile native window awards, river intake, supply swaps and mission goals."""

from math import isclose, isfinite

TARGET = dict(extinguished=18, saved=60000, level=3, max_lost=0, max_active=0)
TOTAL = 374330
WINDOWS = 108


def rescue_score(m):
    if not m["poured"] or not m["extinguished"]:
        return 0.0
    exposed = m["saved"] + m["lost"] + m["at_risk"]
    protected = m["saved"] / max(TARGET["saved"], exposed)
    fires = min(1, m["extinguished"] / TARGET["extinguished"])
    levels = 0 if m["end"] else min(2, m["level"] - 1)
    return (50 * protected + 30 * fires + 10 * levels) / 100


def check_awards(m, steps):
    if type(m["awards"]) is not list or len(m["awards"]) > steps:
        raise ValueError("Invalid award log")
    totals = [0, 0, 0, 0]
    last = 0
    for row in m["awards"]:
        if type(row) is not list or len(row) != 5 or any(type(v) is not int or v < 0 for v in row):
            raise ValueError("Invalid award entry")
        step, outs, saved, burnt, lost = row
        if not last < step <= steps or not 1 <= outs + burnt <= WINDOWS:
            raise ValueError("Unexpected award order or count")
        for count, price in ((outs, saved), (burnt, lost)):
            if price % 10 or not 2400 * count <= price <= 5000 * count:
                raise ValueError("Inconsistent native window value")
        last = step
        totals = [a + b for a, b in zip(totals, row[1:])]
    if totals != [m[k] for k in ("extinguished", "saved", "burnt", "lost")]:
        raise ValueError("Inconsistent incident totals")


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    for key in ("ticks", "level", "capacity", "upgraded_at", "extinguished", "saved",
                "burnt", "lost", "total", "active", "at_risk", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid native counter")
    for key in ("river_litres", "water", "supply_gain", "poured", "height_y", "hp"):
        if type(m[key]) not in (int, float) or not isfinite(m[key]) or m[key] < 0:
            raise ValueError("Invalid native gauge")
    steps = final["steps"]
    ticks = m["ticks"]
    end = m["end"]
    if (m["family"] != family or end not in (None, "lost", "heli")
            or not 0 <= steps * 30 - ticks <= (29 if end else 0)
            or m["level"] != 1 + ticks // 1800):
        raise ValueError("Unexpected mission, level or clock")
    if (m["total"] != TOTAL or m["burnt"] + m["active"] > WINDOWS or m["lost"] > TOTAL
            or (m["lost"] * 2 >= TOTAL) != (end == "lost") or m["hp"] > 100
            or (end == "heli" and m["hp"] != 0) or not 60 <= m["height_y"] <= 462):
        raise ValueError("Invalid damage evidence")
    if (m["at_risk"] % 10 or not 2400 * m["active"] <= m["at_risk"] <= 5000 * m["active"]
            or m["at_risk"] + m["lost"] > TOTAL):
        raise ValueError("Inconsistent value of active fires")
    check_awards(m, steps)

    # The second delivery is beyond every mission's action budget.
    when = m["upgraded_at"]
    if when:
        if (not 2198 <= when <= min(ticks, 3309) or m["capacity"] != 240
                or not 40 <= m["supply_gain"] <= 240):
            raise ValueError("Invalid delivery")
    elif m["capacity"] != 200 or m["supply_gain"]:
        raise ValueError("Unexpected supply water")
    balance = 200 + m["river_litres"] + m["supply_gain"] - m["poured"]
    if (m["water"] > m["capacity"] or abs(balance - m["water"]) > .002
            or m["poured"] / 1.3 + m["river_litres"] / 3 > ticks + .002):
        raise ValueError("Inconsistent bucket accounting")
    value = rescue_score(m)
    won = value == 1
    if (type(m["rescue_score"]) not in (int, float) or m["rescue_score"] != value
            or m["win"] != int(won) or final["success"] != won
            or not isclose(final["return"], value, rel_tol=0, abs_tol=1e-10)
            or final["terminated"] != (won or end is not None) or final["truncated"]):
        raise ValueError("Inconsistent Hot Property result")
