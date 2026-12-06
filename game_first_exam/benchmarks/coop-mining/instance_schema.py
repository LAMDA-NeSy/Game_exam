"""Frozen Coop Mining scenarios and target-score contract."""

BENCHMARK = "coop-mining"
SCHEMA_VERSION = "1.0.0"
FIELDS = {"engine_commit", "target"}
METRICS = {"target_fraction"}
PROFILES = {"mining-rgb-v1"}
REDUCERS = {("family_macro", "1.0.0")}
ENGINE_COMMIT = "700f646626c46b34292ae72b7007305afc85e8c0"
ACTIONS = ("NOOP", "FORWARD", "BACKWARD", "STEP_LEFT", "STEP_RIGHT", "TURN_LEFT", "TURN_RIGHT", "MINE")
SCENARIOS = {"cooperators": "coop_mining_0", "mixed-residents": "coop_mining_1",
             "partner-choice": "coop_mining_5", "iron-competition": "coop_mining_2"}


def validate(instance):
    if SCENARIOS.get(instance["family"]) != instance["env_id"]:
        raise ValueError("unknown Coop Mining family or scenario")
    seed = 7 if instance["family"] == "cooperators" else 3
    if instance["seed"] != seed or instance["max_steps"] != 1000 or instance["engine_commit"] != ENGINE_COMMIT:
        raise ValueError("unsupported frozen Coop Mining engine, seed, or step budget")
    if type(instance["target"]) is not int or instance["target"] <= 0:
        raise ValueError("Coop Mining target must be a positive integer")
    if instance["capabilities"] != {"images": True, "action_mode": "enum", "timing": "action-stepped",
                                   "native_truncation": True}:
        raise ValueError("invalid Coop Mining capabilities")
    if instance["metric_spec"]["success_label"] != "target_reached":
        raise ValueError("invalid Coop Mining success label")
