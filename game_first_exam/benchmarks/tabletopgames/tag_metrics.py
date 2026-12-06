"""Verify the native result and the binary win metric in sealed TAG evidence."""
from math import isfinite

RETURNS = {"WIN_GAME": 1, "DRAW_GAME": 0, "LOSE_GAME": -1}


def validate_metrics(final, instance):
    metrics = final["metrics"]
    for name in ("native_tick", "native_round"):
        if type(metrics[name]) is not int or metrics[name] < 0:
            raise ValueError(f"invalid TAG {name}")
    results, scores = metrics["native_results"], metrics["native_scores"]
    if final["terminated"]:
        if (metrics["native_game_status"] != "GAME_END" or type(results) is not list
                or len(results) != instance["players"] or any(result not in RETURNS for result in results)
                or type(scores) is not list or len(scores) != instance["players"]
                or any(type(score) not in (int, float) or not isfinite(score) for score in scores)):
            raise ValueError("invalid TAG terminal results")
        reward = RETURNS[results[instance["seat"]]]
    else:
        if metrics["native_game_status"] != "GAME_ONGOING" or results is not None or scores is not None:
            raise ValueError("a TAG episode stopped before the native verdict")
        reward = 0
    if (final["return"] != reward or type(metrics["win"]) is not int
            or metrics["win"] != int(reward == 1) or final["success"] != (reward == 1)):
        raise ValueError("inconsistent TAG win")
