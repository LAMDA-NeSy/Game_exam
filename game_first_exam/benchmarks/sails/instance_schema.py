BENCHMARK = "sails"
SCHEMA_VERSION = "1.0.0"
FIELDS = set()
PROFILES = {"native-state-v1"}
METRICS = {"win"}
REDUCERS = {("family_macro", "1.0.0")}
SCENARIOS = {'dock': (42, 6), 'wharf': (42, 7), 'bay': (42, 13), 'cape': (42, 14), 'coast': (42, 16), 'harbors': (42, 18), 'circuit': (42, 19), 'passage': (42, 21), 'fleet': (42, 22), 'convoy': (42, 26), 'charter': (42, 30), 'admiral': (42, 36)}


def validate(value):
    family = value["family"]
    if family not in SCENARIOS or value["env_id"] != BENCHMARK + "-" + family:
        raise ValueError("Unknown scenario")
    if (value["seed"], value["max_steps"]) != SCENARIOS[family]:
        raise ValueError("Scenario seed or budget changed")
    if value["capabilities"] != {"images": False, "action_mode": "enum", "timing": "action-stepped",
                                  "native_truncation": False}:
        raise ValueError("Unexpected capabilities")
    if value["metric_spec"] != {"primary": "win", "reducer": "family_macro",
                                "reducer_version": "1.0.0", "success_label": "task_solved"}:
        raise ValueError("Unexpected scoring rules")
