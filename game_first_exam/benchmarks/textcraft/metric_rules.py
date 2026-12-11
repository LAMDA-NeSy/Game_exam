"""Check the sealed match outcome independently of the player's output."""


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["ticks"] != final["steps"] or m["opponent"] != instance["opponent"]:
        raise ValueError("Match does not agree with the sealed run")
    if m["winner"] not in (None, 1, 2) or final["truncated"]:
        raise ValueError("Invalid TextCraft outcome")
    finished = m["winner"] is not None or m["ticks"] == instance["max_steps"] or m["centers"] == [0, 0]
    if finished != final["terminated"]:
        raise ValueError("Unexpected match termination")
    expected = {(1, 0): 1, (0, 1): 2, (1, 1): None, (0, 0): None}
    if expected[tuple(m["centers"])] != m["winner"]:
        raise ValueError("Winner disagrees with surviving command centers")
    win = m["winner"] == 1
    if final["success"] != win or m["win"] != int(win) or final["return"] != int(win):
        raise ValueError("Invalid TextCraft score")
