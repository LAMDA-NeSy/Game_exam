LEVELS = {'parcel': 3, 'pair': 5, 'stairs': 19, 'corridor': 14, 'rows': 6, 'cluster': 7, 'shelves': 8, 'square': 9, 'loop': 12, 'spiral': 16, 'circuit': 10, 'tower': 20, 'race': 22, 'detour': 18}
TARGETS = {'parcel': 1, 'pair': 2, 'stairs': 1, 'corridor': 1, 'rows': 3, 'cluster': 4, 'shelves': 5, 'square': 4, 'loop': 4, 'spiral': 2, 'circuit': 4, 'tower': 5, 'race': 4, 'detour': 3}


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or type(m["grid"]) is not list
            or not all(type(row) is str and row for row in m["grid"])
            or any(type(m[k]) is not bool for k in ("ran", "crashed"))
            or any(type(m[k]) is not int or m[k] < 0 for k in ("length", "executed", "win"))):
        raise ValueError("Invalid execution summary")
    grid = "".join(m["grid"])
    pending = sum(c in "ABCDE" for c in grid)
    delivered = grid.count("G")
    ran = m["ran"]
    won = ran and not m["crashed"] and pending == 0
    if (m["length"] + int(ran) != final["steps"] or m["executed"] > 1024
            or (ran and not m["crashed"] and m["executed"] < m["length"]) or (m["crashed"] and not ran)
            or (not ran and m["executed"]) or 2 * delivered > m["executed"]
            or pending + delivered != TARGETS[family] or m["win"] != int(won)
            or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != ran or final["truncated"]):
        raise ValueError("Inconsistent execution summary")
