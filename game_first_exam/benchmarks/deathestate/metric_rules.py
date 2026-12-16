TARGETS = [12, 28, 48, 70, 88, 106, 123, 138, 150]
LEVELS = {'parcel01': [1], 'parcel02': [2], 'parcel03': [3], 'parcel04': [4], 'parcel05': [5], 'parcel06': [6], 'parcel07': [7], 'parcel08': [8], 'parcel09': [9]}


def validate_metrics(final, instance):
    m = final["metrics"]
    levels = LEVELS[instance["family"]]
    n = m["cleared"]
    if any(type(m[k]) is not int or m[k] < 0 for k in
           ("win", "cleared", "level", "decisions")):
        raise ValueError("Invalid counters")
    won = n == len(levels)
    if (m["family"] != instance["family"] or m["decisions"] != final["steps"]
            or n > min(len(levels), final["steps"]) or type(m["lost"]) is not bool
            or m["level"] != levels[min(n, len(levels)-1)]
            or type(m["covered"]) is not int or not 0 <= m["covered"] <= 225
            or won != (m["covered"] >= TARGETS[m["level"] - 1])
            or type(m["won"]) is not bool
            or won != m["won"] or (won and m["lost"])
            or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["lost"])):
        raise ValueError("Inconsistent level progression")
