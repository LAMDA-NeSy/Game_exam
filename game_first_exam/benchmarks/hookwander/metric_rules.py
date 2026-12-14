from math import isfinite

# Spawn, required islands, crystal sequence, cast cap, reserve, final pad, height.
TARGETS = {
    "ledge": (0, [0], [], 0, 0, 0, 0),
    "runway": (5, [15], [], 2, 65, 15, 0),
    "staircase": (0, [1, 2], [1], 0, 0, 3, 0),
    "needle": (2, [], [3], 2, 65, 7, 0),
    "ravine": (1, [], [2], 1, 45, 5, 0),
    "viaduct": (3, [8], [4], 1, 85, 9, 0),
    "archipelago": (4, [10, 12, 13], [5], 3, 40, -1, 0),
    "relay": (0, [1, 2, 3], [1, 2], 1, 50, 5, 0),
    "updraft": (5, [15], [], 2, 4, -1, 1150),
    "spire": (6, [40, 17], [], 1, 20, 17, 0),
    "summit": (5, [15], [6], 4, 16, 16, 0),
    "vault": (6, [40, 17, 41], [7], 2, 25, -1, 0),
}


def qualifies(state, family):
    spawn, islands, crystals, casts, reserve, pad, height = TARGETS[family]
    visits = state["visited"]
    return (not state["falls"] and visits[:1] == [spawn]
            and set(islands).issubset(state["landings"])
            and [i for i in visits if i in crystals] == crystals
            and state["casts"] <= casts and state["charge"] >= reserve
            and (pad == -1 or state["platform"] == pad)
            and (not height or (state["position"][1] >= height and state["position"][2] <= -5100)))


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    for field, size in (("visited", 8), ("landings", 47)):
        items = m[field]
        if (type(items) is not list or any(type(i) is not int or not 0 <= i < size for i in items)
                or len(set(items)) != len(items)):
            raise ValueError("Invalid contact history")
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or m["visited"][:1] != [TARGETS[family][0]]
            or type(m["platform"]) is not int or not -1 <= m["platform"] < 47
            or (m["platform"] >= 0 and final["steps"] and m["platform"] not in m["landings"])
            or type(m["casts"]) is not int or not 0 <= m["casts"] <= final["steps"]
            or type(m["falls"]) is not int or m["falls"] not in (0, 1)
            or type(m["charge"]) not in (float, int) or not 0 <= m["charge"] <= 100
            or len(m["position"]) != 3 or not all(isfinite(x) for x in m["position"])
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or bool(m["falls"]))):
        raise ValueError("Inconsistent traversal result")
