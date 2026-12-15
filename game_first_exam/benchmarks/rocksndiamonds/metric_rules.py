from instance_schema import level_number


def validate_metrics(final, instance):
    m = final["metrics"]
    level = level_number(instance["family"])
    if m["level"] != level or m["tick"] != final["steps"] or m["status"] not in ("PLAY", "WIN", "LOSS"):
        raise ValueError("Unexpected level, tick or outcome")
    win = m["status"] == "WIN"
    if final["terminated"] != (m["status"] != "PLAY") or final["truncated"]:
        raise ValueError("Unexpected terminal state")
    if final["success"] != win or m["win"] != int(win) or final["return"] != int(win):
        raise ValueError("Result disagrees with native outcome")
