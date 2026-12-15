"""Recompute the live score from the sealed native pinball counters."""

import math

STARTING_TABLE = {"prism": 0, "arc": 1}
BOSS_HP = (1000, 1400, 1800, 3000, 5000)


def defeated(state):
    return state["rank"] + int(state["phase"] in ("transition", "win"))


def score(state):
    return (12 * defeated(state) + 40 * min(1, state["points"] / 50000)) / 100


def validate_metrics(final, instance):
    m = final["metrics"]
    phase, rank, hp, points = (m[k] for k in ("phase", "rank", "hp", "points"))
    if (m["family"] != instance["family"] or m["family"] not in STARTING_TABLE
            or phase not in ("launch", "battle", "aim", "transition", "pick", "win", "lose")
            or type(rank) is not int or not 0 <= rank < len(BOSS_HP)
            or type(hp) not in (int, float) or not 0 <= hp <= BOSS_HP[rank]
            or (hp == 0) != (phase in ("transition", "win"))
            or (phase == "win" and rank != 4) or (phase == "transition" and rank == 4)
            or type(m["coreBalls"]) is not int or m["coreBalls"] < 0
            or (phase == "lose" and m["coreBalls"] != 0)
            or type(points) not in (int, float) or not math.isfinite(points) or points < 0):
        raise ValueError("Invalid native pinball counters")
    value = score(m)
    if (type(m["bosses_defeated"]) is not int or m["bosses_defeated"] != defeated(m)
            or type(m["win"]) is not int or m["win"] != int(value == 1)
            or m["pinball_score"] != value or final["success"] != (value == 1)
            or not math.isclose(final["return"], value, abs_tol=1e-10)
            or final["truncated"] or final["terminated"] != (phase in ("win", "lose"))):
        raise ValueError("Inconsistent pinball score")
