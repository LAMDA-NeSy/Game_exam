"""Verify the native extraction count and reference-normalized score."""


def validate_metrics(final, instance):
    metrics = final["metrics"]
    if set(metrics) != {"native_return", "iron", "gold", "target_fraction"}:
        raise ValueError("invalid Coop Mining metric fields")
    iron, gold = metrics["iron"], metrics["gold"]
    if any(type(count) is not int or not 0 <= count <= final["steps"] for count in (iron, gold)):
        raise ValueError("invalid native extraction counts")
    score = iron + 8 * gold
    if metrics["native_return"] != score or final["return"] != score:
        raise ValueError("Coop Mining return disagrees with native extraction counts")
    target = instance["target"]
    if metrics["target_fraction"] != min(1.0, score / target) or final["success"] != (score >= target):
        raise ValueError("Coop Mining return disagrees with the frozen score metric")
