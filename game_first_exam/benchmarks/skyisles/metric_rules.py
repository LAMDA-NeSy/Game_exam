"""Independently verify the sealed contacts, mural order and portal travel."""

import math

GOALS = {"meadow": 0, "sun": 1, "leaf": 2, "harmony": 5, "stars": 5}
CHIMES = {
    "sun": (-27.4, 9.6, 6.2), "leaf": (0.4, 15.6, -27.8), "moon": (4.6, 1.6, 3.6),
    "wave": (31.8, 14.6, 6.4), "star": (-12.2, 4.6, 15.6),
}
ORDER = tuple(CHIMES)
ISLANDS = {"home", "tree", "temple", "koi", "meadow", "windmill", "crystal", "lookout", "stepping", "bonus"}


def point(value):
    if (not isinstance(value, list) or len(value) != 3
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in value)):
        raise ValueError("Invalid 3D position")
    return value


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    steps = final["steps"]
    if (m["family"] != family or type(m["ticks"]) is not int or m["ticks"] != 30 + 6 * steps
            or type(m["falls"]) is not int or not 0 <= m["falls"] <= steps
            or not isinstance(m["notes"], list) or len(m["notes"]) > steps):
        raise ValueError("Invalid action or clock data")
    pos = point(m["position"])
    if m["island"] is not None and m["island"] not in ISLANDS:
        raise ValueError("Invalid supporting island")
    if m["island"] == "meadow" and (abs(pos[1] - 3) > 1e-6 or math.hypot(pos[0] + 14, pos[2] - 18) > 6.000001):
        raise ValueError("Missing meadow surface contact")

    progress = previous = 0
    wrong = False
    for note in m["notes"]:
        name, step = note["name"], note["step"]
        if (type(step) is not int or not previous < step <= steps or name not in CHIMES
                or math.dist(point(note["position"]), CHIMES[name]) > 3.00000001):
            raise ValueError("Invalid chime contact")
        previous = step
        if progress == 5:
            # The final route is still active until the portal has been entered.
            if family != "stars" or note["type"] != "replay":
                raise ValueError("Unexpected post-melody interaction")
            continue
        if family in ("sun", "leaf") and progress == GOALS[family]:
            raise ValueError("Interaction after completing the objective")
        correct = name == ORDER[progress]
        if note["type"] != ("correct" if correct else "wrong"):
            raise ValueError("Wrong mural transition")
        if not correct:
            wrong = True
            if family == "stars" and step != steps:
                raise ValueError("Continued after a wrong note")
        progress = progress + 1 if correct else 0

    if type(m["progress"]) is not int or m["progress"] != progress or m["open"] is not (progress == 5):
        raise ValueError("Invalid portal or melody state")
    crossed = m["crossing"] is not None
    if m["bonus"] is not crossed:
        raise ValueError("Inconsistent bonus island state")
    if crossed and (family != "stars" or progress != 5 or wrong or m["falls"]
                    or math.dist(point(m["crossing"]), (-5.2, 2.1, 3.4)) > 1.70000001
                    or math.dist(pos, (1.5, 90.6, 1.5)) > 1.1):
        raise ValueError("Invalid portal crossing")
    failed = family == "stars" and (wrong or m["falls"] > 0)
    if family == "stars":
        won = crossed and not failed
    elif family == "meadow":
        won = m["island"] == "meadow"
    else:
        won = progress == GOALS[family]
        if won and previous != steps:
            raise ValueError("Continued after last note")
    if (type(m["win"]) is not int or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["terminated"] != (won or failed) or final["truncated"]):
        raise ValueError("Invalid terminal state or score")
