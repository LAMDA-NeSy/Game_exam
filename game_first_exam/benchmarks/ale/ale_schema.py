"""Frozen settings shared by the ALE standard tasks."""
from config_schema import validate_engine_versions

SCHEMA_VERSION = "1.0.0"
FIELDS = {"engine_versions", "mode", "difficulty", "target", "opening"}
METRICS = {"target_fraction"}
PROFILES = {"ale-rgb-v1"}
REDUCERS = {("family_macro", "1.0.0")}
ENGINE_VERSIONS = {"ale-py": "0.12.1", "gymnasium": "1.2.3"}


def validate_flavor(instance, env_id, tasks, actions):
    validate_engine_versions(instance["engine_versions"], ENGINE_VERSIONS)
    if instance["env_id"] != env_id or instance["family"] not in tasks:
        raise ValueError("unknown ALE game or task family")
    keys = ("mode", "difficulty", "target")
    if any(type(instance[key]) is not int for key in keys) or tuple(
        instance[key] for key in keys
    ) != tasks[instance["family"]]:
        raise ValueError("ALE mode, difficulty or target differs from frozen task")
    opening = instance["opening"]
    if not isinstance(opening, list) or any(
        not isinstance(run, list) or len(run) != 2 or type(run[0]) is not int
        or not 1 <= run[0] <= 3000 or not isinstance(run[1], str) or run[1] not in actions
        for run in opening
    ) or sum(count for count, _ in opening) > 3000:
        raise ValueError("invalid ALE opening")
    if type(instance["max_steps"]) is not int or instance["max_steps"] != 3000:
        raise ValueError("ALE tasks require the common 3000-action cap")
    if instance["capabilities"] != {"images": True, "action_mode": "enum", "timing": "action-stepped",
                                    "native_truncation": True}:
        raise ValueError("incorrect ALE capabilities")
    if instance["metric_spec"]["success_label"] != "target_reached":
        raise ValueError("incorrect ALE success label")
