"""Validate each cleared blind and recover the exponential score from verified clears."""
import math

from instance_schema import RUNS, progress_score


def validate_metrics(final, instance):
    m = final["metrics"]
    seed, deck, stake = RUNS[instance["family"]]
    if (instance["seed"], m["deck"], m["stake"]) != (seed, deck, stake):
        raise ValueError("Wrong run")
    count = m["blinds_cleared"]
    if (type(count) is not int or not 0 <= count <= 24 or count != len(m["scores"])
            or count != len(m["targets"]) or not count <= m["plays"] <= final["steps"]
            or any(not (math.isfinite(s) and s >= t > 0) for s, t in zip(m["scores"], m["targets"]))):
        raise ValueError("Invalid blind record")
    expected = progress_score(count)
    won = count == 24
    # The native flag is set during Ante 8 boss resolution even on a failed hand.
    # Only a completed round with all 24 targets can count as a full clear.
    boss_loss = count == 23 and m["phase"] == "GAME_OVER" and m["ante"] == 8
    if (type(m["native_win"]) is not bool or (m["native_win"] != won and not boss_loss)
            or (won and m["phase"] != "ROUND_EVAL")
            or final["terminated"] != (won or m["phase"] == "GAME_OVER") or final["truncated"]
            or final["success"] != won or m["win"] != int(won)
            or type(m["progress"]) not in (int, float)
            or not math.isclose(m["progress"], expected, rel_tol=1e-12)
            or not math.isclose(final["return"], expected, rel_tol=1e-12)):
        raise ValueError("Outcome disagrees with native progress")
