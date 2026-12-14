LEVELS = {'islet': 6, 'delta': 9, 'seal': 4, 'arch': 11, 'reef': 12, 'mist': 5, 'channel': 8, 'strait': 10}


def validate_metrics(final, instance):
    m = final["metrics"]
    level = LEVELS[instance["family"]]
    goals = {"RAINBOW GEM!"} if level in (9, 11) else {"SEAL OPENED!"}
    if level in (6, 11):
        goals.add("THE SHADOW IS TRAPPED!")
    won = m["result"] in goals
    loss = m["result"] in {"THE SHADOW GOT THE GEM!", "THE SHADOW OPENED THE SEAL!",
                           "TRAPPED BY THE SHADOW!"}
    if (m["family"] != instance["family"] or m["level"] != level
            or type(m["turns"]) is not int or m["turns"] != final["steps"]
            or type(m["win"]) is not int or m["win"] != int(won)
            or m["lost"] is not loss or bool(m["result"]) != (won or loss)
            or (m["result"] == "SEAL OPENED!" and not m["hasKey"])
            or (m["hasKey"] and m["enemyKey"]) or final["success"] != won
            or final["return"] != int(won) or final["truncated"]
            or final["terminated"] != (won or loss)):
        raise ValueError("Inconsistent island outcome")
