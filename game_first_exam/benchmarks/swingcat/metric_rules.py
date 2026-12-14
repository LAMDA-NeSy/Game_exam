TARGETS = {'stairs': ([3.5, 53.5], 8, 10, 54.5, 0, 0, 4), 'finish': ([86, 5.5], 0, 100, 0, 0, 0, 4), 'crossing': ([16, 53.5], 22, 25, 52.5, 0, 0, 4), 'descent': ([92, 13.5], 85, 89, 5.5, 0, 0, 4), 'pocket': ([32, 41.5], 25, 28, 38.5, 0, 0, 5), 'hanging': ([24, 52.5], 33, 38, 53.5, 1, 7, 4), 'terrace': ([69, 35.5], 56, 59, 19.5, 1, 8, 4), 'clover': ([27, 38.5], 35, 37, 31.5, 1, 12, 5), 'cavern': ([90, 44.5], 76, 78, 36.5, 1, 15, 4), 'summit': ([16, 53.5], 38, 39, 53.5, 1, 20, 4), 'ravine': ([41, 15.5], 58, 60, 19.5, 2, 23, 4), 'orchard': ([33, 31.5], 40, 45, 15.5, 1, 8, 6), 'ridge': ([3.5, 53.5], 36, 39, 53.5, 2, 20, 4), 'expedition': ([27, 38.5], 43, 45, 15.5, 2, 25, 6)}


def qualifies(s, family):
    _, left, right, y, hooks, frames, reach = TARGETS[family]
    if s["falls"]:
        return False
    if family == "finish":
        return s["won"]
    return (s["grounded"] and not s["rope"] and left <= s["x"] <= right
            and abs(s["y"]-y) <= .1 and s["hooks"] >= hooks
            and s["swings"] >= frames and s["reach"] >= reach)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    won = qualifies(m, family)
    if (m["family"] != family or type(m["win"]) is not int or m["win"] != int(won)
            or any(type(m[k]) is not bool for k in ("grounded", "rope", "won"))
            or any(type(m[k]) is not int or m[k] < 0 for k in ("hooks", "swings", "falls", "reach"))
            or not 4 <= m["reach"] <= 7 or m["hooks"] > final["steps"]
            or not m["hooks"] <= m["swings"] <= 8*final["steps"]
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or bool(m["falls"]) or m["won"])):
        raise ValueError("Invalid landing result")
