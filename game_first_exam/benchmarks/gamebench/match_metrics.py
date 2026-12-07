"""Check the native score pair against trusted episode completion and reward."""


def check(final, instance, draws=()):
    metrics = final["metrics"]
    if not isinstance(metrics, dict) or set(metrics) != {"win", "native_returns"}:
        raise ValueError("invalid GameBench metrics")
    returns = metrics["native_returns"]
    if final["terminated"]:
        if (type(returns) is not list or any(type(value) not in (int, float) for value in returns)
                or tuple(returns) not in ((1, 0), (0, 1), *draws)):
            raise ValueError("invalid terminal GameBench returns")
        value = returns[instance["seat"]]
    else:
        if returns is not None:
            raise ValueError("unfinished match reports native returns")
        value = 0
    won = value == 1
    if (final["truncated"] or final["return"] != value or final["success"] != won
            or type(metrics["win"]) is not int or metrics["win"] != int(won)):
        raise ValueError("inconsistent GameBench outcome")
