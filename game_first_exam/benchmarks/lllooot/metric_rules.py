"""Check sealed counters, map coverage and the native mansion exit."""

# Native level, loot count, discoverable tiles, tiles seen at spawn, width,
# height and guard count. These are fixed by the standard instances.
MANSIONS = {
    "purse":  (1, 2, 154, 19, 23, 18, 0),
    "survey": (2, 3, 210, 20, 21, 21, 1),
    "escape": (3, 5, 303, 75, 31, 20, 3),
    "shadow": (4, 5, 357, 39, 31, 23, 3),
    "vault":  (5, 9, 471, 23, 31, 34, 5),
}

# A zero loot quota uses the game's own all-loot requirement.
TARGETS = {
    "purse":  dict(loot=1, mapped=0, escape=False, ghost=False, key=False),
    "survey": dict(loot=2, mapped=70, escape=False, ghost=False, key=False),
    "escape": dict(loot=0, mapped=100, escape=True, ghost=False, key=False),
    "shadow": dict(loot=0, mapped=100, escape=True, ghost=True, key=False),
    "vault":  dict(loot=0, mapped=100, escape=True, ghost=True, key=True),
}
COUNTERS = ("level", "turns", "x", "y", "hp", "loot", "total", "mapped", "seen",
            "cells", "spotted", "knockouts")
FLAGS = ("ready", "escaped", "key")


def qualifies(m, family):
    goal = TARGETS[family]
    return (m["hp"] > 0 and m["mapped"] >= goal["mapped"]
            and m["loot"] >= (goal["loot"] or m["total"])
            and (not goal["escape"] or m["escaped"])
            and (not goal["ghost"] or m["spotted"] == 0)
            and (not goal["key"] or m["key"]))


def lost(m, family):
    return (m["hp"] == 0 or (TARGETS[family]["ghost"] and m["spotted"] > 0)
            or (m["escaped"] and not qualifies(m, family)))


def validate_metrics(final, instance):
    m, family, steps = final["metrics"], instance["family"], final["steps"]
    if m["family"] != family:
        raise ValueError("Mansion mismatch")
    for k in COUNTERS + ("win",):
        if type(m[k]) is not int or m[k] < 0:
            raise ValueError("Invalid counter")
    for k in FLAGS:
        if type(m[k]) is not bool:
            raise ValueError("Invalid game flag")

    level, total, cells, initial, width, height, guards = MANSIONS[family]
    if (m["level"], m["total"], m["cells"]) != (level, total, cells):
        raise ValueError("Map or loot supply mismatch")
    if (not initial <= m["seen"] <= cells or m["mapped"] != 100 * m["seen"] // cells
            or m["loot"] > total or m["ready"] != (m["seen"] == cells and m["loot"] == total)):
        raise ValueError("Inconsistent loot or coverage")
    x, y, turns = m["x"], m["y"], m["turns"]
    if (x >= width or y >= height or turns + int(m["escaped"]) > steps
            or m["loot"] > 2 * turns or m["knockouts"] > turns or m["spotted"] > guards * turns
            or (turns == 0 and m["seen"] != initial)):
        raise ValueError("Impossible position or turn counters")
    if (m["hp"] > 5 or (not m["spotted"] and m["hp"] != 5)
            or (not guards and m["knockouts"]) or (m["key"] and (level != 5 or not turns))):
        raise ValueError("Invalid guard history")
    if m["escaped"] and (not m["ready"] or not m["hp"]
                         or (x not in (0, width - 1) and y not in (0, height - 1))):
        raise ValueError("Invalid exit")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or lost(m, family)) or final["truncated"]):
        raise ValueError("Inconsistent result")
