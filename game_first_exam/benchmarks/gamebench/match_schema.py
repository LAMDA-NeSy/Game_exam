from config_schema import validate_engine_versions

GAMEBENCH_VERSION = "0.0.1.g2968355fcf3d9a0870e4ff9f53f201ca404c3415"
FIELDS = {"engine_versions", "opponent_depth", "seat"}
METRICS = {"win"}
PROFILES = {"gamebench-board-v1"}
REDUCERS = {("family_macro", "1.0.0")}


def validate_match(instance, benchmark, opponents, versions, max_steps):
    validate_engine_versions(instance["engine_versions"], {"gamebench": GAMEBENCH_VERSION, **versions})
    if instance["env_id"] != benchmark or instance["max_steps"] != max_steps:
        raise ValueError("unsupported native environment or action budget")
    if instance["capabilities"] != {"images": False, "action_mode": "text", "timing": "action-stepped",
                                    "native_truncation": False}:
        raise ValueError("unsupported GameBench capabilities")
    condition = (instance["seat"], instance["opponent_depth"])
    if (any(type(value) is not int for value in condition)
            or condition != opponents.get(instance["family"])
            or instance["metric_spec"]["success_label"] != "native_win"):
        raise ValueError("unsupported GameBench match profile")
