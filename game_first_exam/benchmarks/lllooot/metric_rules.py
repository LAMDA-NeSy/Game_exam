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

COUNTERS = ("level", "turns", "x", "y", "hp", "loot", "total", "mapped", "seen",
            "cells", "spotted", "knockouts")
FLAGS = ("ready", "escaped", "key")


def score(m):
    collection = .25 * m["loot"] / m["total"]
    if not m["escaped"]:
        return collection
    return .60 + collection + .15 / (1 + m["spotted"])


def closed(m):
    return m["escaped"] or m["hp"] == 0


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
    expected = score(m)
    if (type(m["score"]) not in (int, float) or m["score"] != expected
            or m["win"] != int(expected == 1) or final["success"] != (expected == 1)
            or abs(final["return"] - expected) > 1e-9
            or final["terminated"] != closed(m) or final["truncated"]):
        raise ValueError("Inconsistent result")
