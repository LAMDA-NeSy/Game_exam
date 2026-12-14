TARGETS = {'debut': (0, 0, 47, 1, 3), 'circuit': (0, 1, 48, 1, 3), 'corners': (0, 2, 49, 2, 2), 'gates': (0, 3, 50, 2, 2), 'sprint': (1, 0, 62, 3, 2), 'escort': (1, 1, 63, 3, 1), 'patrol': (1, 2, 64, 4, 1), 'rally': (1, 3, 1, 4, 1), 'chase': (2, 0, 77, 5, 1), 'series': (2, 1, 78, 6, 1), 'streak': (2, 2, 79, 8, 0), 'champion': (2, 3, 1, 10, 0)}


def qualifies(s, family):
    _, _, _, points, cap = TARGETS[family]
    return s["points"] >= points and s["against"] <= cap and (points != 10 or s["ended"])


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    mode, layout, _, _, cap = TARGETS[family]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or m["mode"] != ("ROOKIE", "REGULAR", "VETERAN")[mode]
            or m["maze"] != ("CROSSROADS", "BUNKERS", "PINWHEEL", "GAUNTLET")[layout]
            or any(type(m[k]) is not int or not 0 <= m[k] <= 10 for k in ("points", "against"))
            or m["points"] + m["against"] > final["steps"] or type(m["ended"]) is not bool
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["ended"] or m["against"] > cap)):
        raise ValueError("Invalid duel outcome")
