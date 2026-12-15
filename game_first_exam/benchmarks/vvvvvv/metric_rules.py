import math


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["tick"] != final["steps"] or m["family"] != instance["family"]:
        raise ValueError("Episode identity or timing mismatch")
    hits = m["gate_frames"]
    if (type(hits) is not list or len(hits) > 9
            or any(type(t) is not int or not 1 <= t <= 2 * final["steps"] for t in hits)
            or any(x >= y for x, y in zip(hits, hits[1:]))):
        raise ValueError("Invalid checkpoint history")
    if (type(m["trinkets"]) is not int or m["trinkets"] not in (0, 1)
            or type(m["dying"]) is not int or type(m["deaths"]) is not int or m["deaths"] < 0):
        raise ValueError("Invalid native counters")
    died = m["dying"] > 0 or m["deaths"] > 0
    ended = died or m["trinkets"] == 1
    won = not died and m["trinkets"] == 1 and len(hits) == 9
    expected = "WIN" if won else "LOSS" if ended else "PLAY"
    score = (len(hits) + int(won)) / 10
    if (m["status"] != expected or final["terminated"] != ended or final["truncated"]
            or m["win"] != int(won) or final["success"] != won or m["progress"] != score
            or not math.isclose(final["return"], score, abs_tol=1e-12)):
        raise ValueError("Native outcome and reported progress disagree")
