TARGETS = {'grove': (42, 2, 0, 0, 89), 'inlet': (44, 1, 2, 0, 89), 'dune': (45, 2, 3, 0, 87), 'tidal': (46, 3, 4, 0, 87), 'palms': (43, 2, 5, 0, 83), 'shore': (50, 5, 4, 0, 84), 'timber': (48, 4, 6, 0, 82), 'reef': (53, 6, 4, 1, 82), 'camp': (54, 9, 4, 0, 79)}


def qualifies(state, family):
    _, wood, blocks, food, hp = TARGETS[family]
    return (state["wood"] >= wood and len(state["blocks"]) >= blocks
            and state["crabs"] >= food and state["hp"] >= hp)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or any(type(m[k]) is not int or m[k] < 0 for k in ("wood", "crabs"))
            or type(m["blocks"]) is not list or len(set(m["blocks"])) != len(m["blocks"])
            or len(m["blocks"]) > 16*final["steps"] or m["hp"] > 100 + m["crabs"]
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["hp"] < 0)):
        raise ValueError("Invalid resource result")
