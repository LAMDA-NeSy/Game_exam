LEVELS = {'bay': 1,
          'arc': 3,
          'strait': 4,
          'shoal': 11,
          'cove': 7,
          'reef': 12,
          'glade': 6,
          'delta': 8,
          'sound': 9,
          'harbor': 10,
          'inlet': 2,
          'rapids': 5}


def at_goal(pixels, goal):
    # The release samples the centre of each 2x2 cell at the end of each four-frame interval.
    return any(sum((2*(p//2)+1-g)**2 for p, g in zip(point, goal)) < (0.07*128)**2
               for point in pixels)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or m["level"] != LEVELS[family] or type(m["win"]) is not int
            or type(m["center"]) is not list or len(m["center"]) != 2
            or any(type(q) is not int or not 0 <= q <= 255 for q in m["center"])
            or type(m["count"]) is not int or not 0 <= m["count"] <= 65536
            or type(m["gap"]) is not int or not 0 <= m["gap"] <= 400
            or type(m["end"]) is not bool or type(m["won"]) is not bool
            or type(m["contact"]) is not bool or m["contact"] != m["won"]
            or m["end"] != (m["won"] or not m["count"])
            or (m["won"] and (m["gap"] > 11 or not m["count"]))):
        raise ValueError("Invalid native flow result")
    won = m["won"]
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["truncated"] or final["terminated"] != m["end"]):
        raise ValueError("Inconsistent flow score")
