"""Validate native stroke and cup events without loading the simulator."""

from math import isfinite

# Course index (0 denotes the engine's practice hole), par, stroke cap, cup rim.
EXAMS = {
    "practice": (0, 2, 2, [0, 0, -6]),
    "leap": (4, 3, 3, [0, 0, -24]),
    "bend": (1, 3, 3, [27, 1.5, -9]),
    "windmill": (2, 4, 4, [30, 0, 6]),
    "finale": (9, 5, 3, [30, 0, 18]),
}


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    index, par, cap, cup = EXAMS[family]
    if (m["family"] != family or m["course"] != index or m["par"] != par
            or m["cup"] != cup or m["stroke_limit"] != cap):
        raise ValueError("Unexpected Mini Golf Mania course or objective")
    for key in ("course", "par", "stroke_limit", "frames", "strokes", "win"):
        if type(m[key]) is not int:
            raise ValueError("Expected integer counters")
    mode = m["mode"]
    sunk = mode == "in_hole"
    frames, strokes = m["frames"], m["strokes"]
    if mode not in ("moving", "aiming", "in_hole") or not 0 <= strokes <= cap:
        raise ValueError("Invalid ball mode or stroke count")
    if not 0 <= 15 * final["steps"] - frames <= (14 if sunk else 0):
        raise ValueError("Inconsistent simulation clock")
    if type(m["shots"]) is not list or len(m["shots"]) != strokes:
        raise ValueError("Missing stroke records")
    prev = -1
    for row in m["shots"]:
        if type(row) is not list or len(row) != 3 or not all(type(v) is int for v in row):
            raise ValueError("Invalid shot data")
        frame, angle, power = row
        if (not prev < frame < frames or frame % 15 or not 0 <= angle < 360
                or not 6 <= power <= 100):
            raise ValueError("Invalid launch time, angle or power")
        prev = frame
    if type(m["hazards"]) is not list:
        raise ValueError("Missing hazard ledger")
    prev = 0
    for row in m["hazards"]:
        if type(row) is not list or len(row) != 3:
            raise ValueError("Invalid hazard event")
        shot, frame, reason = row
        if (type(shot) is not int or type(frame) is not int or not 0 < shot <= strokes
                or not prev < frame <= frames or frame <= m["shots"][shot - 1][0]
                or (shot < strokes and frame > m["shots"][shot][0])
                or reason not in ("water", "cliff_fall")):
            raise ValueError("Inconsistent hazard event")
        prev = frame
    if (type(m["ball"]) is not list or len(m["ball"]) != 3 or
            any(type(x) not in (float, int) or not isfinite(x) for x in m["ball"])):
        raise ValueError("Invalid ball position")
    if not strokes and mode != "aiming":
        raise ValueError("Ball left tee without a stroke")
    if sunk:
        event = {"holeNumber": index or 1, "totalStrokes": strokes,
                 "par": par, "scoreRelative": strokes - par}
        if (m["sink"] != event or any(type(v) is not int for v in m["sink"].values())
                or m["ball"] != [cup[0], cup[1] - 0.2, cup[2]]):
            raise ValueError("Inconsistent native cup event or resting position")
    elif m["sink"] is not None:
        raise ValueError("Unexpected cup event")
    closed = sunk or (strokes == cap and mode == "aiming")
    if (m["win"] != int(sunk) or final["success"] != sunk or final["return"] != int(sunk)
            or final["terminated"] != closed or final["truncated"]):
        raise ValueError("Inconsistent Mini Golf Mania result")
