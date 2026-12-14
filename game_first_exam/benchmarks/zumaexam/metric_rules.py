# Fixed color stream, maximum remaining marbles, minimum size of one match.
TARGETS = {'pair': (42, 29, 3),
 'links': (47, 23, 4),
 'focus': (51, 19, 4),
 'arc': (56, 17, 4),
 'bridge': (55, 14, 4),
 'bend': (52, 10, 4),
 'spiral': (50, 6, 4),
 'orbit': (54, 2, 4),
 'lattice': (53, 1, 4),
 'jewel': (49, 0, 0),
 'cascade': (45, 0, 0),
 'canyon': (46, 0, 0),
 'vortex': (48, 0, 0),
 'eclipse': (43, 0, 0),
 'finale': (44, 0, 0)}


def qualifies(state, family):
    _, max_left, minimum = TARGETS[family]
    return (not state["lost"] and
            (state["cleared"] or (state["left"] <= max_left and state["largest"] >= minimum)))


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or any(type(m[k]) is not int or m[k] < 0 for k in ("left", "removed", "pops", "hits", "largest"))
            or any(type(m[k]) is not bool for k in ("lost", "cleared"))
            or m["cleared"] != (m["left"] == 0) or (m["cleared"] and m["lost"])
            or m["removed"] + m["left"] != 30 + m["hits"]
            or not m["pops"] <= m["hits"] <= final["steps"]
            or bool(m["pops"]) != bool(m["largest"]) or m["removed"] < 3 * m["pops"]
            or m["largest"] > m["removed"] or m["pops"] * m["largest"] < m["removed"]
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["lost"])):
        raise ValueError("Invalid chain result")
