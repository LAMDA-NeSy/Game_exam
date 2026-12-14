# Native level, piece stream, required block count.
TARGETS = {'planet': (1, 42, 10),
 'crescent': (2, 42, 15),
 'cathedral': (3, 42, 18),
 'spire': (4, 42, 12),
 'palm': (5, 42, 12),
 'compass': (6, 42, 12),
 'wings': (7, 42, 12),
 'cluster': (8, 42, 12),
 'turbine': (9, 42, 12),
 'beacon': (10, 42, 15),
 'rotor': (11, 42, 15),
 'lighthouse': (12, 15, 15)}


def qualifies(state, family):
    return state["result"] == 1 and state["placed"] == state["total"] == TARGETS[family][2]


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or any(type(m[k]) is not int for k in ("placed", "total", "result"))
            or m["total"] != TARGETS[family][2] or m["result"] not in (-1, 0, 1)
            or not 0 <= m["placed"] <= min(m["total"], final["steps"])
            or (m["result"] == 1 and not won) or (m["placed"] == m["total"] and m["result"] == 0)
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (m["result"] != 0)):
        raise ValueError("Invalid placement result")
