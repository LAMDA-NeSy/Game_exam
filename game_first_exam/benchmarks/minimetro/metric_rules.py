"""Grade trusted counters independently of the engine and agent files."""


def validate_metrics(final, instance):
    metrics = final["metrics"]
    if set(metrics) != {"deliveries", "simulation_time_ms"} or any(
            type(v) is not int or v < 0 for v in metrics.values()):
        raise ValueError("invalid player counters")
    score, elapsed = metrics["deliveries"], metrics["simulation_time_ms"]
    steps, limit = final["steps"], instance["native_max_steps"]
    if (score != final["return"] or final["success"] != (score > 0 and not final["sim_error"])
            or (not elapsed and score)):
        raise ValueError("inconsistent delivery score")
    if steps > limit or elapsed > steps * 400 or (final["terminated"] and elapsed < 40000):
        raise ValueError("impossible player clock")
    if final["truncated"] != (steps == limit and not final["terminated"]):
        raise ValueError("inconsistent horizon")
