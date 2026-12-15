def outcome(m):
    return m["covered"] == m["players"] == m["targets"] and m["targets"] > 0, False


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["tick"] != final["steps"] or m["family"] != instance["family"]:
        raise ValueError("Episode identity or timing mismatch")
    won, lost = outcome(m)
    expected = "WIN" if won else "LOSS" if lost else "PLAY"
    if (m["status"] != expected or final["terminated"] != (won or lost) or final["truncated"]
            or m["win"] != int(won) or final["success"] != won or final["return"] != int(won)):
        raise ValueError("Native outcome and reported score disagree")
