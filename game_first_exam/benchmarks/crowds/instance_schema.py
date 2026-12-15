"""Fixed network plans and action budgets for all 15 native scenarios."""
import json
from pathlib import Path

BENCHMARK = "crowds"
SCHEMA_VERSION = "1.0.0"
FIELDS = set()
PROFILES = {"native-state-v1"}
METRICS = {"coverage"}
REDUCERS = {("family_macro", "1.0.0")}
SCENARIOS = {
    "bridge": (1601, 4),
    "cascade": (51602, 45),
    "deadline": (51603, 59),
    "firebreak": (1604, 5),
    "quarantine": (41605, 42),
    "lifeline": (51606, 60),
    "spark": (61607, 16),
    "threshold": (41608, 30),
    "tipping": (31609, 38),
    "coalition": (61610, 22),
    "balance": (41611, 42),
    "consensus": (51612, 60),
    "forum": (61613, 47),
    "dissent": (41614, 94),
    "pluralism": (41615, 118),
}
FAMILIES = tuple(SCENARIOS)


def load_layout(family):
    """Only the simulator and verifier need scenario data at runtime."""
    return json.loads(Path(__file__).with_name("scenarios.json").read_text())[family]


def validate(value):
    family = value["family"]
    if family not in SCENARIOS or value["env_id"] != BENCHMARK + "-" + family:
        raise ValueError("Unknown scenario")
    if (value["seed"], value["max_steps"]) != SCENARIOS[family]:
        raise ValueError("Scenario seed or budget changed")
    if value["capabilities"] != {"images": False, "action_mode": "enum", "timing": "action-stepped",
                                  "native_truncation": False}:
        raise ValueError("Unexpected capabilities")
    if value["metric_spec"] != {"primary": "coverage", "reducer": "family_macro",
                                "reducer_version": "1.0.0", "success_label": "task_solved"}:
        raise ValueError("Unexpected scoring rules")
