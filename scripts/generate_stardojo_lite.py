#!/usr/bin/env python3
"""Regenerate the frozen StarDojo-Lite task folders and development suite."""

import hashlib
import json
from pathlib import Path
import re
import sys

import files_image
import task_conventions as tc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game_first_exam/runtime"))
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/stardojo"))
import instance_schema as schema

GAME = ROOT / "game_first_exam/benchmarks/stardojo"
TASKS = ROOT / "game_first_exam/tasks"
EXAMPLE = TASKS / "babaisai/babaisai-goto-win-i01-standard"
IMAGE_DIR = ROOT / "game_first_exam/images/stardojo-files"
IMAGE_TAG = "ghcr.io/mll-lab-nu/efe:stardojo-files-0.1.0"
OLD_IMAGE = files_image.image("babaisai-files")
AMD64_BASE = "sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4"
BASE_INDEX = "sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"
ORACLES = {
    "craft_1_wood_fence": ["move 0 5", "move -2 1", *["use 2"] * 6, "move -1 0",
                          *["use 3"] * 6, "craft Wood Fence"],
    "go_to_bed": ["move 0 5", "move 0 -5", "move 0 -1", "interact 0",
                  "move 0 -2", "move 6 0", "move 1 0", "wait", "choose_option 1 0 0"],
}


def image():
    IMAGE_DIR.mkdir(exist_ok=True)
    paths = [p for p in GAME.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    data = {
        "image": IMAGE_TAG,
        "source": GAME.relative_to(ROOT).as_posix(),
        "files": {p.relative_to(GAME).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)},
    }
    manifest = IMAGE_DIR / "FILES.json"
    manifest.write_text(json.dumps(data, indent=2) + "\n")
    oci, _ = files_image.oci("stardojo-files")
    data["image"] += "@sha256:" + hashlib.sha256(oci).hexdigest()
    manifest.write_text(json.dumps(data, indent=2) + "\n")
    (IMAGE_DIR / "VERSION").write_text("0.1.0\n")
    return data["image"]


def put(task, file, data, mode=0o644):
    path = task / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    path.chmod(mode)


def task_readme(name, description, row, oracle, base):
    return f"""# {name}

| | |
|---|---|
| Benchmark | StarDojo-Lite |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: this suite uses an isolated game service) |
| Simulator / robot | `stardojo` / `game-agent` |
| Family / instance | `{row["family"]}` / Lite index {row["index"]} |
| Oracle | `{oracle}` |
| Agent time budget | 900 s |
| Base image | `{base}` |

## Task
{description}

## Difficulty
Upstream difficulty is {row["difficulty"]}.

## Reference solution
{"A fixed trace is available for this validation task." if oracle == "full" else "This task has no bundled reference trace."}

## Verification
The separate verifier reads the simulator's sealed native task completion record.

## Resources
"""


def instruction(description, limit):
    return f"""# StarDojo-Lite

{description}

## Rules

Use the game client from a program in `/app`. Each accepted command uses one of {limit} actions. The world pauses between commands. This episode has no reset. The game scores 1 when its task evaluator records completion, and 0 otherwise.

## Client

```python
from game_client import GameClient

game = GameClient()
state = game.observe()
game.save_image(state, "/app/output/view.png")
print(state["step"], state["observation"]["location"])
# Syntax example. This executes one action.
state = game.step("move 0 1", expected_step=state["step"])
print(state["done"], state["steps_remaining"], state["time_left_s"])
```

Read the latest observation before continuing after a lost response. Stop when `done` is true.

## Observations

Each state includes a 1280 × 720 game image, player position in tiles, facing, health, energy, money, inventory, current item, date, time, active menu and nearby tiles. Tile coordinates are absolute. Positive X points right and positive Y points down. The screenshot can be saved using the client.

## Actions

| Command | Arguments |
|---|---|
| `move DX DY` | Relative tile offsets, each from −35 to 35 |
| `choose_item SLOT`, `attach_item SLOT` | Inventory slot 0–35, starting at zero |
| `use DIRECTION`, `interact DIRECTION` | Up 0, right 1, down 2, left 3 |
| `choose_option INDEX QUANTITY DIRECTION` | Menu index starting at 1, or 0 to close. Use quantity 0 when irrelevant. Direction 0 buys or takes and 1 sells or puts. |
| `craft RECIPE` | English recipe name. Some recipe names differ from the resulting item name. |
| `open_map`, `exit_menu`, `unattach_item`, `wait` | No arguments. Waiting advances the game briefly. |
"""


def build_task(name, env_id, row, reference):
    folder = TASKS / "stardojo" / name
    limit = schema.LIMITS[row["difficulty"]]
    description = row["name"].replace("_", " ").capitalize() + "."
    instance = {
        "schema_version": "game-instance/2.2", "protocol": "game-standard/2.2", "adapter_version": "1.0.0",
        "benchmark": "stardojo", "env_id": env_id, "family": row["family"], "seed": 0,
        "initial_state_sha256": schema.initial_binding(row), "engine_commit": schema.ENGINE_COMMIT,
        "engine_versions": schema.VERSIONS, "max_steps": limit, "difficulty": row["difficulty"],
        "capabilities": schema.CAPABILITIES, "observation_profile": "local-rgb-v1", "metric_spec": schema.METRIC_SPEC,
    }
    payload = json.dumps(instance, indent=2) + "\n"
    for file in ("environment/sim/instance.json", "tests/instance.json"):
        put(folder, file, payload)
    agent = (EXAMPLE / "environment/Dockerfile").read_text().replace(BASE_INDEX, AMD64_BASE)
    base = agent.splitlines()[0].split(maxsplit=1)[1]
    put(folder, "environment/Dockerfile", agent)
    compose = (EXAMPLE / "environment/docker-compose.yaml").read_text()
    compose = compose.replace("      - rcb_observe:/run/rcb-observe:ro   # rcb-monitor",
        "      - rcb_observe:/run/rcb-observe:ro   # rcb-monitor\n"
        "      - ${RCB_STARDOJO_ASSETS:?prepare licensed StarDojo assets}:/opt/stardew-assets:ro", 1)
    put(folder, "environment/docker-compose.yaml", compose)
    sim = (EXAMPLE / "environment/sim/Dockerfile").read_text().replace(OLD_IMAGE, reference).replace(BASE_INDEX, AMD64_BASE)
    sim = sim.replace("SDL_VIDEODRIVER=dummy", "SDL_VIDEODRIVER=x11")
    # Native runtimes can size thread pools from host CPUs instead of the sim's CPU quota.
    sim = sim.replace("SDL_AUDIODRIVER=dummy", "SDL_AUDIODRIVER=dummy DOTNET_PROCESSOR_COUNT=3 "
                      "LP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1")
    sim = sim.replace("libgl1 libglib2.0-0", "xvfb xauth libgl1 libgl1-mesa-dri libglib2.0-0 libopenal1 libasound2 "
                      "libx11-6 libxcursor1 libxi6 libxrandr2 libsdl2-2.0-0 libicu72")
    sim = sim.replace("COPY instance.json /srv/instance.json",
                      f"COPY --from={reference} /catalog.json /srv/catalog.json\nCOPY instance.json /srv/instance.json")
    put(folder, "environment/sim/Dockerfile", sim)
    verifier = (EXAMPLE / "tests/Dockerfile").read_text().replace(OLD_IMAGE, reference).replace(BASE_INDEX, AMD64_BASE)
    verifier = verifier.replace("RUN chmod", f"COPY --from={reference} /catalog.json /tests/catalog.json\nRUN chmod")
    put(folder, "tests/Dockerfile", verifier)
    put(folder, "tests/test.sh", (EXAMPLE / "tests/test.sh").read_text(), 0o755)
    cfg = (EXAMPLE / "task.toml").read_text().replace(EXAMPLE.name, name)
    cfg = "\n".join(line.rstrip() for line in cfg.splitlines())+"\n"
    cfg = cfg.replace('description = "Follow the existing winning rule and reach its goal object."',
                      "description = " + json.dumps(description))
    cfg = cfg.replace('"babaisai", "puzzle", "rule-manipulation"', '"stardojo", "stardew-valley"')
    cfg = cfg.replace('simulator = "babaisai"', 'simulator = "stardojo"')
    cfg = cfg.replace('family = "goto-win"', f'family = "{row["family"]}"')
    oracle = "full" if row["name"] in ORACLES else "none"
    cfg = cfg.replace('oracle = "full"', f'oracle = "{oracle}"').replace("2117382936", "0").replace("600.0", "900.0")
    if oracle == "none":
        cfg = cfg.replace('oracle = "none"', 'oracle = "none"\noracle_evidence = "No reference trace is bundled for this Lite task."')
    put(folder, "task.toml", cfg)
    put(folder, "instruction.md", instruction(description, limit))
    put(folder, "README.md", task_readme(name, description, row, oracle, base))
    if oracle == "full":
        put(folder, "solution/actions.json", json.dumps(ORACLES[row["name"]], indent=2) + "\n")
        put(folder, "solution/solve.sh", """#!/bin/bash
set -eu
cd /solution
python3 - <<'PY'
import json
from game_client import GameClient
game = GameClient(startup_timeout=90)
state = game.observe()
for action in json.load(open("actions.json")):
    if state["done"]:
        break
    state = game.step(action, state["step"])
PY
""", 0o755)
    tc.normalize(folder)


def main():
    reference = image()
    rows = []
    for env_id, row in schema.CATALOG.items():
        slug = re.sub(r"[^a-z0-9]+", "-", row["name"].lower()).strip("-")
        name = f'stardojo-{row["family"]}-{row["index"]:02d}-{slug}-standard'
        build_task(name, env_id, row, reference)
        rows.append(f'[[tasks]]\nname = "{name}"\nbenchmark = "stardojo"\nfamily = "{row["family"]}"\n')
    path = ROOT / "configs/game_suites/stardojo-lite.toml"
    path.write_text('schema_version = "game-suite/2.1"\nname = "stardojo-lite-v1.0.0"\n'
                    'version = "1.0.0"\ntier = "development"\n'
                    'files_images = ["connection-files", "game-files", "stardojo-files"]\n\n' + "\n".join(rows))
    exported = ROOT / "game_first_exam/tests/benchmarks/stardojo/exported.toml"
    exported.parent.mkdir(parents=True, exist_ok=True)
    exported.write_text('[protocols]\nstandard = "game-standard/2.2"\n\n' +
                        "\n".join(row.split('benchmark = ')[0] for row in rows))
    print(f"Generated {len(rows)} StarDojo-Lite tasks")


if __name__ == "__main__":
    main()
