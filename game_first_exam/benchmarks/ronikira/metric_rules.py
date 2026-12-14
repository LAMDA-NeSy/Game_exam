LEVELS = {'duet': [1], 'relay': [7], 'switchback': [20], 'crossroads': [26, 39], 'marathon': [17, 23, 29], 'pivot': [3, 10, 14, 18], 'cascade': [4, 9, 13, 22, 37], 'vault': [2, 8, 15, 19, 24], 'labyrinth': [6, 16, 21, 25, 38], 'gauntlet': [5, 11, 12, 27, 28], 'endurance': [31, 32, 33, 34, 35, 36, 40, 30]}


def validate_metrics(final, instance):
    m = final["metrics"]
    levels = LEVELS[instance["family"]]
    n = m["cleared"]
    if any(type(m[k]) is not int or m[k] < 0 for k in
           ("win", "cleared", "level", "swipes", "coins", "total")):
        raise ValueError("Invalid counters")
    won = n == len(levels)
    if (m["family"] != instance["family"] or m["swipes"] != final["steps"]
            or n > min(len(levels), final["steps"]) or type(m["lost"]) is not bool
            or m["level"] != levels[min(n, len(levels)-1)]
            or not 0 < m["total"] or m["coins"] > m["total"]
            or won != (m["coins"] == m["total"]) or (won and m["lost"])
            or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or m["lost"])):
        raise ValueError("Inconsistent level progression")
