from service_rules import CONTRACTS, efficiency, met


def validate_metrics(final, instance):
    m = final["metrics"]
    contract = CONTRACTS.get(instance["family"])
    count = contract["train_count"] if contract else {"commuter": 3, "express": 8, "junction": 14, "rushhour": 22, "terminal": 32}[instance["family"]]
    if len(m["arrivals"]) != count or m["tick"] != final["steps"] or m["deadline"] != instance["max_steps"]:
        raise ValueError("Unexpected train count or schedule")
    arrived = all(m["arrivals"])
    if contract:
        if [t is not None for t in m["arrival_ticks"]] != m["arrivals"]:
            raise ValueError("Arrival times disagree with train states")
        if any(t is not None and not 1 <= t <= m["tick"] for t in m["arrival_ticks"]):
            raise ValueError("Invalid arrival time")
        if "due_ticks" in contract:
            for key, value in efficiency(contract, m).items():
                if m[key] != value:
                    raise ValueError("Inconsistent dispatch statistics")
    win = arrived and (contract is None or met(contract, m))
    if final["terminated"] != (arrived or m["tick"] == m["deadline"]) or final["truncated"]:
        raise ValueError("Unexpected train termination")
    if final["success"] != win or m["win"] != int(win):
        raise ValueError("Arrival count disagrees with result")
