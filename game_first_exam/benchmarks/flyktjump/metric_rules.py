LEVELS = {"leap": 6, "tunnel": 4, "shaft": 2, "horizon": 3, "relay": 5,
          "tower": 1, "spire": 7, "return": 8, "escape": 9}


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or type(m["win"]) is not int or m["win"] not in (0, 1)
            or type(m["level"]) is not int or m["level"] != LEVELS[family]
            or type(m["dead"]) is not bool or type(m["won"]) is not bool
            or m["dead"] and m["won"] or m["win"] != int(m["won"])
            or final["success"] != m["won"] or final["return"] != m["win"]
            or final["truncated"] or final["terminated"] != (m["won"] or m["dead"])):
        raise ValueError("Invalid escape result")
