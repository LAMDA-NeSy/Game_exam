"""Check the native combo ledger and goals independently of the Node process."""

from math import isfinite

RAIL = ["flat rail", "Boardslide", 120]
LEDGE = ["long ledge", "50-50 Grind", 144]
CURB = ["nw curb", "50-50 Grind", 120]
TARGETS = {
    "kickoff": dict(points=250, tricks=["Kickflip"], manual_ticks=0, course=[], speed=2),
    "medley": dict(points=2400, tricks=["Kickflip", "Tre Flip"], manual_ticks=90,
                   course=[], speed=1),
    "rotation": dict(points=8000, tricks=["FS 180 Kickflip", "BS 180 Heelflip", "Tre Flip",
                                          "Pop Shove-It"], manual_ticks=90, course=[], speed=1),
    "transfer": dict(points=8000, tricks=["Tre Flip"], manual_ticks=90,
                     course=[RAIL, LEDGE], speed=1),
    "coastline": dict(points=25000, tricks=["Kickflip", "Tre Flip"], manual_ticks=90,
                      course=[RAIL, LEDGE, CURB], speed=1),
}


def qualifies(m, family):
    target = TARGETS[family]
    if (m["mode"] != "ride" or m["speed"] < target["speed"]
            or m["banked"] < target["points"]):
        return False
    last = m["last"]
    if not all(any(name.endswith(trick) for name, *_ in last) for trick in target["tricks"]):
        return False
    manual = max((t for name, _, _, t in last if name == "Manual"), default=0)
    if manual < target["manual_ticks"]:
        return False
    remaining = iter(last)
    return all(any(site == feature and name == style and t >= duration
                   for name, _, site, t in remaining)
               for feature, style, duration in target["course"])


def check_line(line, value, ticks):
    if type(line) is not list or len(line) > ticks:
        raise ValueError("Invalid native combo")
    total = duration = 0
    for entry in line:
        if type(entry) is not list or len(entry) != 4:
            raise ValueError("Missing trick fields")
        name, points, feature, t = entry
        if (type(name) is not str or not name or type(points) is not int or points <= 0
                or type(t) is not int or t < 0):
            raise ValueError("Invalid trick entry")
        if name in {"50-50 Grind", "Coping 50-50", "Boardslide", "Ledge Slide"}:
            rate = 120 if "50-50" in name else 170
            if (type(feature) is not str or not feature or t < 1
                    or abs(points - 50 - rate * max(0.6, t / 120)) > 0.501):
                raise ValueError("Inconsistent grind award")
        elif feature is not None:
            raise ValueError("Unexpected grind site")
        elif name == "Manual":
            if t < 42 or abs(points - 20 - t * 80 / 120) > 0.501:
                raise ValueError("Inconsistent manual award")
        elif t or points > 2500:
            raise ValueError("Invalid landing award")
        duration += t
        total += points
    if duration > ticks or value != total * len(line):
        raise ValueError("Inconsistent combo time or multiplier")
    return duration


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or m["controls"] != "pro"
            or m["mode"] not in ("ride", "air", "grind", "bail")):
        raise ValueError("Unexpected exam or rider state")
    for key in ("ticks", "pending", "banked", "best", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid native counter")
    if type(m["speed"]) not in (float, int) or not isfinite(m["speed"]) or m["speed"] < 0:
        raise ValueError("Invalid riding speed")
    fall = m["mode"] == "bail"
    ticks = m["ticks"]
    if not 0 <= 18 * final["steps"] - ticks <= (17 if fall else 0):
        raise ValueError("Unexpected physics clock")
    held = check_line(m["line"], m["pending"], ticks)
    held += check_line(m["last"], m["banked"], ticks)
    if (held + (138 if m["banked"] else 0) > ticks or m["best"] < m["banked"]
            or bool(m["best"]) != bool(m["last"]) or (fall and m["pending"])):
        raise ValueError("Inconsistent bank history")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or fall) or final["truncated"]):
        raise ValueError("Inconsistent skatepark result")
