"""Reconcile native window awards, river intake, supply swaps and mission goals."""

from math import isfinite

TARGETS = {
    "alarm": dict(extinguished=1, water=80, max_river_litres=0),
    "river": dict(extinguished=2, river_litres=100, water=200, max_height_y=300),
    "containment": dict(extinguished=7, saved=22000, max_lost=0, max_active=0),
    "resupply": dict(extinguished=10, river_litres=300, capacity=240, hp=90, max_lost=5000),
    "nightwatch": dict(level=3, extinguished=18, river_litres=500, capacity=240, hp=95,
                       saved=65000, max_lost=3000, max_active=0),
}
TOTAL = 374330
WINDOWS = 108


def qualifies(m, family):
    if m["end"] is not None:
        return False
    for key, value in TARGETS[family].items():
        if key.startswith("max_"):
            if m[key[4:]] > value:
                return False
        elif m[key] < value:
            return False
    return True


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
                "burnt", "lost", "total", "active", "win"):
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
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or end is not None) or final["truncated"]):
        raise ValueError("Inconsistent Hot Property result")
