"""One frozen 20-match series, with a pre-calibrated target bank per map."""
BENCHMARK = "halite"
SCHEMA_VERSION = "1.0.0"
FIELDS = set()
PROFILES = {"native-league-v1"}
PRIMARY = "net_deposit_score"
METRICS = {PRIMARY}
REDUCERS = {("family_macro", "1.0.0")}
SEED = 101
TURNS = 120
OPENING = 5000
TARGETS = (
    20000, 15000, 20000, 18000, 18000, 20000, 18000, 19000, 18000, 19000,
    17000, 20000, 16000, 14000, 16000, 16000, 18000, 17000, 15000, 15000,
)


def validate(value):
    if (value["family"], value["env_id"]) != ("league", "halite-league"):
        raise ValueError("Unknown scenario")
    if (value["seed"], value["max_steps"]) != (SEED, TURNS * len(TARGETS)):
        raise ValueError("Scenario seed or budget changed")
    if value["capabilities"] != {"images": False, "action_mode": "text", "timing": "action-stepped",
                                  "native_truncation": False}:
        raise ValueError("Unexpected capabilities")
    if value["metric_spec"] != {"primary": PRIMARY, "reducer": "family_macro",
                                "reducer_version": "1.0.0", "success_label": "task_solved"}:
        raise ValueError("Unexpected scoring rules")
