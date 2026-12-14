TARGETS = {'inbound': (46, 1, 60), 'parcel': (92, 2, 150), 'queue': (138, 3, 240), 'customs': (184, 4, 320), 'freight': (230, 5, 400), 'transfer': (276, 6, 480), 'rush': (322, 7, 560), 'terminal': (368, 8, 640), 'warehouse': (414, 9, 720)}


def qualifies(s, family):
    _, level, score = TARGETS[family]
    return s["done"] == 4*level and s["score"] >= score


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or any(type(m[k]) is not int for k in ("done", "total", "seconds", "score"))
            or m["total"] != 4*TARGETS[family][1] or not 0 <= m["done"] <= m["total"]
            or m["done"]*2 > final["steps"] or m["score"] > m["done"]*20 or m["score"] % 10
            or m["seconds"] != 120-final["steps"]+int(m["done"] == m["total"])
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (m["done"] == m["total"] or m["seconds"] == 0)):
        raise ValueError("Invalid dock outcome")
