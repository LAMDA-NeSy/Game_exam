"""Validate native score, incremental return and termination without conflating the two flags."""
import math


def validate_metrics(final, instance):
    metrics = final["metrics"]
    score, maximum = metrics["score"], metrics["max_score"]
    if type(maximum) is not int or maximum != instance["max_score"]:
        raise ValueError("wrong maximum score")
    initial = metrics["initial_score"]
    if type(initial) is not int or initial != instance["initial_score"]:
        raise ValueError("wrong starting score")
    if type(score) is not int or score > maximum or score - initial != final["return"]:
        raise ValueError("inconsistent native score and reward increments")
    normalized = metrics["normalized_score"]
    if type(normalized) not in (int, float) or not math.isclose(normalized, score / maximum):
        raise ValueError("inconsistent normalized score")
    for key in ("won", "game_over"):
        if type(metrics[key]) is not int or metrics[key] not in (0, 1):
            raise ValueError("invalid native outcome flag")
    if final["success"] != bool(metrics["won"]) or final["terminated"] != bool(metrics["won"] or metrics["game_over"]):
        raise ValueError("inconsistent native outcome")
    # A single command can advance multiple native turns; don't cap this by API calls.
    if type(metrics["native_moves"]) is not int or metrics["native_moves"] < 0:
        raise ValueError("invalid native move count")
