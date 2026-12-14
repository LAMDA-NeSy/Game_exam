TARGETS = {'bay': (1, 203, 185), 'arc': (3, 238, 180), 'strait': (4, 187, 190), 'shoal': (11, 123, 410), 'cove': (7, 150, 155), 'reef': (12, 185, 95), 'glade': (6, 187, 52), 'delta': (8, 158, 36), 'sound': (9, 149, 37), 'harbor': (10, 132, 100), 'inlet': (2, 190, 385), 'rapids': (5, 210, 425)}


def qualifies(s, family):
    _, gap, count = TARGETS[family]
    stable = family != "inlet" or (s["center"][0] <= 90 and s["center"][1] >= 166)
    return stable and s["count"] >= count and s["gap"] <= gap


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or type(m["center"]) is not list or len(m["center"]) != 2
            or any(type(q) is not int or not 0 <= q <= 255 for q in m["center"])
            or type(m["count"]) is not int or not 0 <= m["count"] <= 65536
            or type(m["gap"]) is not int or not 0 <= m["gap"] <= 400
            or type(m["end"]) is not bool or type(m["won"]) is not bool
            or (not m["count"] and not m["end"]) or (m["won"] and not m["end"])
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["end"])):
        raise ValueError("Invalid flow result")
