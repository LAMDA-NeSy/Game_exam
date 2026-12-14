TARGETS = {'opening': (1, 1, 0), 'angle': (2, 1, 0), 'turn': (0, 1, 0), 'fork': (4, 3, 0), 'pass': (5, 3, 0), 'flank': (3, 2, 0), 'path': (7, 1, 0), 'lure': (8, 2, 1), 'bridge': (9, 3, 1), 'refuge': (6, 4, 0), 'climb': (11, 7, 4), 'gate': (10, 6, 3), 'citadel': (12, 9, 2)}


def qualifies(state, family):
    return bool(state["allies"]) and len(state["rivals"]) <= TARGETS[family][2]


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    cells = [(x, y) for x, y, kind, facing in m["allies"] + m["rivals"]]
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or len(cells) != len(set(cells)) or any(not 0 <= v < 9 for p in cells for v in p)
            or not 0 <= TARGETS[family][1] - len(m["rivals"]) <= m["ticks"] <= final["steps"]
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or not m["moves"])):
        raise ValueError("Inconsistent board result")
