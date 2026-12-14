TARGETS = {'dock': (42, 3, 2502), 'wharf': (43, 4, 2381), 'bay': (44, 5, 6113), 'cape': (45, 6, 3801), 'coast': (46, 7, 2992), 'harbors': (47, 8, 8889), 'circuit': (48, 9, 21751), 'passage': (49, 9, 3594), 'fleet': (50, 9, 22006)}


def qualifies(state, family):
    return state["cash"] >= TARGETS[family][2] and not any(state["hold"].values())


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or type(m["cash"]) is not int or m["cash"] <= 0
            or type(m["hold"]) is not dict or type(m["win"]) is not int
            or not set(m["hold"]) <= {"Wheat", "Cotton", "Tools", "Spices", "Gold"}
            or any(type(q) is not int or q < 0 for q in m["hold"].values())):
        raise ValueError("Invalid cargo or cash")
    won = qualifies(m, family)
    if (won and final["steps"] < 3 or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["truncated"] or final["terminated"] != won):
        raise ValueError("Inconsistent market result")
