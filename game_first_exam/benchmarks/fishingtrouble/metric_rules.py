"""Exam objectives and independent checks on the sealed fishing ledger."""

from collections import Counter
from math import ceil

TARGETS = {
    "landing": dict(days=1, caught=1),
    "tackle": dict(days=2, line=1, pole=1, caught=7),
    "shoal": dict(days=3, caught=20, Basic2=5, earned=150, pole=1, sinker=1),
    "deepwater": dict(days=4, caught=26, Basic2=11, earned=275, line=2, deepest=2000, missed=0),
    "eel": dict(days=5, caught=35, Eel=1, earned=420, line=2, sinker=2, missed=0),
}
PRICES = {
    "line": (10, 100, 300, 640, 950),
    "pole": (20, 40, 99, 450, 1000),
    "sinker": (33, 120, 300, 500, 1500),
    "hook": (50, 150, 500, 900, 1600),
    "magnet": (2700,),
    "shield": (3000,),
}
VALUE = {"Basic": 5, "Basic2": 14, "Eel": 40, "Jelly": 90, "Biggo": 130, "Cthulhu": 9000}
MULTIPLIER = (1, 1.2, 1.5, 1.9, 2.3, 3)


def _harvest(m, goal):
    return all((m["landed"][key] if key in VALUE else m[key]) >= value
               for key, value in goal.items() if key not in PRICES and key not in ("days", "missed"))


def lost(m, family):
    goal = TARGETS[family]
    if "missed" in goal and m["missed"] > goal["missed"]:
        return True
    if m["days"] >= goal["days"]:
        return m["phase"] != "shop" or not _harvest(m, goal)
    return False


def qualifies(m, family):
    goal = TARGETS[family]
    return (m["phase"] == "shop" and not lost(m, family) and _harvest(m, goal)
            and all(m[k] >= goal.get(k, 0) for k in PRICES))


def validate_metrics(final, instance):
    m = final["metrics"]
    family, steps = instance["family"], final["steps"]
    if m["family"] != family or m["phase"] not in ("cast", "dive", "arrows", "shop"):
        raise ValueError("Fishing scenario or phase mismatch")
    if type(m["paid"]) is not bool or set(m["landed"]) != set(VALUE):
        raise ValueError("Invalid profile or species")
    for key in ("days", "ticks", "deepest", "caught", "missed", "best", "gold", "earned",
                "instant", "win", *PRICES):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid fishing counter")
    for count in m["landed"].values():
        if type(count) is not int or count < 0:
            raise ValueError("Invalid species count")
    if (not 6*steps <= m["ticks"] <= 400*steps or m["days"] > TARGETS[family]["days"]
            or m["days"] > steps or m["deepest"] > 13400
            or m["caught"]*4 > steps or m["best"] > m["caught"]
            or bool(m["best"]) != bool(m["caught"])):
        raise ValueError("Inconsistent clock or catch history")
    spent = 15000 if m["paid"] else 0
    for kind, schedule in PRICES.items():
        if m[kind] > len(schedule):
            raise ValueError("Unknown equipment tier")
        spent += sum(schedule[:m[kind]])
    if m["gold"] + spent != m["earned"]:
        raise ValueError("Unbalanced shopping account")

    sales, pending = m["sales"], m["pending"]
    if (type(sales) is not list or len(sales) != m["days"] or type(pending) is not list
            or (pending and m["phase"] != "arrows") or (m["phase"] == "shop" and not sales)):
        raise ValueError("Inconsistent day boundaries")
    fish = Counter(pending)
    sale_gold = previous = 0
    for i, (level, batch) in enumerate(sales):
        if (type(level) is not int or not previous <= level <= m["hook"]
                or (i == 0 and level != 0) or type(batch) is not list):
            raise ValueError("Invalid sale")
        previous = level
        fish.update(batch)
        for species in batch:
            sale_gold += ceil(VALUE[species]*MULTIPLIER[level])
    largest = max([len(pending)] + [len(batch) for _, batch in sales])
    if (fish != Counter(m["landed"]) or sum(fish.values()) != m["caught"]
            or m["earned"] != sale_gold + m["instant"] or m["best"] > largest
            or (not m["missed"] and m["best"] != largest)):
        raise ValueError("Catch or sale mismatch")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or lost(m, family)) or final["truncated"]):
        raise ValueError("Invalid fishing verdict")
