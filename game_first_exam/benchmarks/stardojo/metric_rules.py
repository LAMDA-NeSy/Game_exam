"""Check the native binary completion result from the isolated simulator."""

import math

from config_schema import mapping


def validate_metrics(final, instance):
    metrics = final["metrics"]
    mapping(metrics, {"success", "native_quantity", "native_steps"}, label="StarDojo metrics")
    success = metrics["success"]
    if type(success) is not int or success not in (0, 1) or bool(success) != final["success"]:
        raise ValueError("invalid native completion")
    quantity = metrics["native_quantity"]
    if type(quantity) not in (int, float) or not math.isfinite(quantity):
        raise ValueError("invalid native task quantity")
    if type(metrics["native_steps"]) is not int or metrics["native_steps"] != final["steps"]:
        raise ValueError("invalid native step count")
    if final["terminated"] != bool(success) or final["truncated"] or final["return"] != success:
        raise ValueError("inconsistent StarDojo terminal reward")
