TARGETS = {'prism': (0, 70, 1000, 1), 'arc': (1, 55, 1000, 2), 'glow': (0, 200, 990, 2), 'flare': (1, 400, 960, 2), 'pulse': (0, 700, 945, 3), 'corona': (1, 850, 870, 3), 'nova': (0, 1350, 770, 3), 'spectrum': (1, 1250, 650, 4)}


def qualifies(state, family):
    _, points, hp, balls = TARGETS[family]
    return (state["phase"] != "lose" and state["points"] >= points
            and (state["rank"] > 0 or state["hp"] <= hp) and state["coreBalls"] >= balls)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or m["phase"] not in ("launch", "battle", "aim", "transition", "pick", "win", "lose")
            or type(m["rank"]) is not int or not 0 <= m["rank"] <= 4
            or type(m["coreBalls"]) is not int or m["coreBalls"] < 0
            or type(m["points"]) not in (int, float) or m["points"] < 0
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["phase"] in ("win", "lose"))):
        raise ValueError("Invalid pinball result")
