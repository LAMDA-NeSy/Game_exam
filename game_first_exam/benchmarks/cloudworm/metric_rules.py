from math import isfinite

ROOMS = {f"room{n:02}": n for n in range(1, 22)}


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    x, y = m["feet"]
    ex, ey = m["exit"]
    won = not m["lost"] and abs(x - ex) < 15 and abs(y - ey) < 24
    if (m["family"] != family or type(m["room"]) is not int or m["room"] != ROOMS[family]
            or type(m["win"]) is not int or m["win"] != int(won)
            or type(m["lost"]) is not bool
            or type(m["frames"]) is not int or not final["steps"] <= m["frames"] <= 12 * final["steps"]
            or not all(type(v) in (float, int) and isfinite(v) for v in (x, y, ex, ey))
            or ex % 24 != 12 or ey % 24 or not (0 < ex < 624 and 0 < ey <= 336)
            or final["success"] != won or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["lost"])):
        raise ValueError("Invalid portal traversal result")
