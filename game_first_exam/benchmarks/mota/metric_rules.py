"""Compute achievement from the final simulator evidence, also in isolation."""

# Target floor, minimum attack and defence at the same instant.
GATES = {"ascent": ("MT11", 0, 0), "sentinel": ("MT21", 60, 55),
         "citadel": ("MT35", 120, 175), "summit": ("MT41", 130, 230)}
TRUE_END = "纯净版-TE（生命）"


def outcome(m):
    if any(type(m[k]) is not int for k in ("hp", "atk", "def")):
        raise ValueError("Invalid hero evidence")
    if m["family"] == "finale":
        reached = m["floor"] == "MT50" and m["ending"] == TRUE_END
    else:
        floor, attack, defence = GATES[m["family"]]
        reached = (m["floor"] == floor and m["atk"] >= attack and m["def"] >= defence
                   and m["ending"] is None)
    if reached and m["hp"] > 0:
        return "WIN"
    if m["ending"] is not None or m["hp"] <= 0:
        return "LOSS"
    return "PLAY"


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["tick"] != final["steps"] or m["family"] != instance["family"]:
        raise ValueError("Episode identity or timing mismatch")
    expected = outcome(m)
    won = expected == "WIN"
    if (m["status"] != expected or final["terminated"] != (expected != "PLAY")
            or final["truncated"] or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won)):
        raise ValueError("Tower outcome and reported score disagree")
