BENCHMARK = "rtsarena"
SCHEMA_VERSION = "1.0.0"
PROGRAM = "rts-arena-program/1.0"
FIELDS = {
    "program_protocol",
    "briefing_version",
    "development_s",
    "practice_ticks",
    "l0_games",
    "l3_games",
    "score_weights",
}
METRICS = {"weighted_win_rate"}
REDUCERS = {("family_macro", "1.0.0")}
PROFILES = {"fog-controller-v1"}


def validate(instance):
    if (
        instance["family"] != "duel"
        or instance["env_id"] != "duel-ladder-v1"
        or instance["program_protocol"] != PROGRAM
        or instance["briefing_version"] != "1.1.0"
        or instance["seed"] != 2026
        or instance["development_s"] != 1800
        or instance["practice_ticks"] != 450000
        or instance["max_steps"] is not None
        or instance["score_weights"] != [1, 2]
        or instance["l0_games"] != 4
        or instance["l3_games"] != 8
        or instance["initial_state_sha256"]
        != "9fea600f1949142ff5151dd80093635619d2038385060234de2784e58b1a653c"
    ):
        raise ValueError("unsupported RTS competition")


def bindings(root, repo):
    def tree(folder, target):
        return {
            target + "/" + p.relative_to(root / folder).as_posix(): p
            for p in (root / folder).rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }

    def service(target, extra):
        names = ["engine.mjs", "sandbox.py", "adapter.py", *extra]
        return {
            **tree("native", target + "/native"),
            **{target + "/" + n: root / n for n in names},
        }

    return {
        "environment/Dockerfile": {
            **{
                "/app/" + name: root / "kit" / name
                for name in ("game_client.py", "tools.json", "catalog.json", "manual.md")
            },
            "/app/service_connection.py": repo
            / "shared/connection/service_connection.py",
        },
        "environment/sim/Dockerfile": service("/srv", ["practice.json", "practice.py"]),
        "tests/Dockerfile": service(
            "/tests",
            [
                "duel-ladder.json",
                "tournament.py",
                "metric_rules.py",
                "render.py",
                "viewer.html",
                "grader.py",
            ],
        ),
    }
