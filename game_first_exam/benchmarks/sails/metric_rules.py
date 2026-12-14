TARGETS = {'dock': (42, 3, 2627, 1, 2, {}), 'wharf': (43, 4, 2461, 1, 3, {}), 'bay': (44, 5, 5848, 1, 4, {'Wheat': 66}), 'cape': (45, 6, 3442, 5, 6, {'Wheat': 44}), 'coast': (46, 7, 1992, 0, 5, {'Cotton': 10}), 'harbors': (47, 8, 5825, 1, 4, {'Wheat': 23, 'Tools': 14}), 'circuit': (48, 9, 21330, 1, 6, {'Cotton': 9, 'Wheat': 40}), 'passage': (49, 9, 202, 1, 6, {'Wheat': 99, 'Tools': 6}), 'fleet': (50, 9, 3074, 2, 4, {'Spices': 4, 'Tools': 6})}


def qualifies(state, family):
    _, _, cash, port, count, hold = TARGETS[family]
    return (state["cash"] >= cash and state["port"] == port and len(state["visited"]) >= count
            and {k: v for k, v in state["hold"].items() if v} == hold)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (not set(m["visited"]) <= set(range(TARGETS[family][1]))
            or m["visited"] != sorted(set(m["visited"])) or 0 not in m["visited"]
            or m["port"] not in m["visited"] or len(m["visited"]) > final["steps"]+1
            or m["family"] != family or type(m["cash"]) is not int or m["cash"] <= 0
            or type(m["hold"]) is not dict or type(m["win"]) is not int
            or not set(m["hold"]) <= {"Wheat", "Cotton", "Tools", "Spices", "Gold"}
            or any(type(q) is not int or q < 0 for q in m["hold"].values())):
        raise ValueError("Invalid cargo or cash")
    won = qualifies(m, family)
    if (won and final["steps"] < 3 or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["truncated"] or final["terminated"] != won):
        raise ValueError("Inconsistent market result")
