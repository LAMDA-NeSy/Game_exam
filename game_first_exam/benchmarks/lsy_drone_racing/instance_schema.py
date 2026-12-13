"""Trusted bindings for the LSY program submission protocol (stdlib only)."""
from pathlib import Path

BENCHMARK = "lsy_drone_racing"
SCHEMA_VERSION = "1.0.0"
PROGRAM = "lsy-drone-racing-program/1.0"
FIELDS = {"program_protocol", "development_s", "practice_level", "official_level", "races", "native_max_steps"}
PROFILES = {"state-16-v1"}
METRICS = {"completion_rate"}
REDUCERS = {("family_macro", "1.0.0")}
HOSTS = ["api.openai.com", "api.deepseek.com", "api.anthropic.com"]


def validate(x):
    if (x["program_protocol"] != PROGRAM or x["family"] != "level2" or x["env_id"] != "DroneRacing-v0"
            or x["seed"] != 1337 or x["max_steps"] is not None
            or x["metric_spec"]["success_label"] != "qualified"
            or x["capabilities"] != dict(images=False, action_mode="text",
                                         timing="action-stepped", native_truncation=True)
            or x["initial_state_sha256"] != "852ba1c9518b58724fa2d57bec28f2d4ba6ba18120894bb5f696f05f7e044a5a"):
        raise ValueError("unrecognized LSY settings")
    for k, expected in dict(development_s=1800, races=20, native_max_steps=1500,
                            practice_level=0, official_level=2).items():
        if type(x[k]) is not int or x[k] != expected:
            raise ValueError("unexpected " + k)


def bindings(config, root):
    if (config["agent"].get("network_mode") != "allowlist"
            or sorted(config["agent"].get("allowed_hosts", [])) != sorted(HOSTS)
            or config["verifier"]["env"].get("LSY_PANEL_KEY") != "${LSY_PANEL_KEY}"):
        raise ValueError("LSY requires model-only egress and verifier panel key")
    base = Path(__file__).parent
    paths = {}
    for dockerfile, dest, names in (
        ("environment/Dockerfile", "/app", ["game_client.py", "controller-requirements.txt"]),
        ("environment/sim/Dockerfile", "/srv", ["practice.py", "adapter.py", "level0.toml"]),
        ("tests/Dockerfile", "/tests", ["grader.py", "adapter.py", "worker.py", "level0.toml",
                                      "level2.toml", "metric_rules.py"]),
    ):
        mapping = {dest + "/" + name: base / name for name in names}
        if dest == "/app":
            mapping["/app/service_connection.py"] = root / "shared/connection/service_connection.py"
        else:
            mapping[dest + "/contracts.py"] = root / "game_first_exam/runtime/contracts.py"
            mapping["/requirements.txt"] = base / "requirements.txt"
            for p in (base / "native").rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    mapping[dest + "/" + str(p.relative_to(base))] = p
        if dest != "/srv":
            for p in (base / "public").rglob("*.py"):
                mapping["/usr/local/lib/python3.12/site-packages/" + str(p.relative_to(base / "public"))] = p
        paths[dockerfile] = mapping
    return paths
