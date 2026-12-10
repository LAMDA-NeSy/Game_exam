#!/usr/bin/env python3
"""Regenerate the frozen StarDojo-Lite task folders and evaluation suite."""

import hashlib
import json
from pathlib import Path
import re
import sys

import files_image
import task_conventions as tc
from set_agent_egress import HOSTS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game_first_exam/runtime"))
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/stardojo"))
import instance_schema as schema

GAME = ROOT / "game_first_exam/benchmarks/stardojo"
TASKS = ROOT / "game_first_exam/tasks"
EXAMPLE = TASKS / "babaisai/babaisai-goto-win-i01-standard"
IMAGE_DIR = ROOT / "game_first_exam/images/stardojo-files"
IMAGE_TAG = "ghcr.io/mll-lab-nu/efe:stardojo-files-0.2.6"
OLD_IMAGE = files_image.image("babaisai-files")
AMD64_BASE = "sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4"
BASE_INDEX = "sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"
ORACLES = {
    "go_to_the_mines_5th_floor_by_elevator": [
        "move 15 3", "move 2 0", "move 24 0", "move 9 -1", "move 1 0",
        "move 25 0", "move 28 0", "move 26 -20", "move 1 -23", "move 0 -10",
        "move 0 -2", "move 22 -6", "move 1 -2", "move 3 -10", "move 2 -11",
        "move 7 -6", "move 4 -1", "move 1 -2", "move 0 -7", "move -1 -2",
        "interact 0", "menu_click 651 386",
    ],
    "purchase_1_chicken": [
        "interact 0", "choose_option 2 0 0", "wait", "menu_click 470 230", "wait",
        "wait", "menu_click 600 410", "wait", "menu_click 774 385",
    ],
    "build_1_big_coop": [
        "interact 0", "choose_option 3 0 0", "menu_click 265 640", "menu_click 265 640",
        "menu_click 910 650", "wait", "wait", "menu_click 131 365", "wait", "wait",
        "choose_option 1 0 0", "choose_option 1 0 0", "move -2 5", "move -9 -11", "move -4 0",
        "move -35 11", "move 1 15", "move 1 9", "choose_item 4", "use 3", "move -1 1",
        "move 24 5", "interact 0", "move 0 -1", "move 7 -1", "choose_option 1 0 0", "move -1 0",
        "move 2 0", "choose_option 1 0 0",
    ],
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
    (IMAGE_DIR / "VERSION").write_text("0.2.6\n")
    return data["image"]


def put(task, file, data, mode=0o644):
    path = task / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    path.chmod(mode)


def task_readme(name, goal, row, oracle, base):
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
{goal}

## Difficulty
Upstream difficulty is {row["difficulty"]}, with a limit of {schema.LIMITS[row["difficulty"]]} accepted actions.

## Reference solution
{"A fixed trace is available for this validation task." if oracle == "full" else "This task has no bundled reference trace."}

## Verification
The separate verifier awards 1 for native completion and 0 for a valid unfinished episode. See the [suite scoring rules](../README.md#scoring-and-limits).

## Resources
"""


GOAL_OVERRIDES = {
    "produce_1_copper_bar_with_furnace": "Use a Furnace to smelt and collect 1 Copper Bar.",
    "produce_1_refined_quartz_with_furnace": "Use a Furnace to smelt and collect 1 Refined Quartz.",
    "cook_1_fried_egg_with_stove": "Use the kitchen stove to cook 1 Fried Egg and collect it in your inventory.",
    "cook_1_salad_with_cookout_kit": "Use a Cookout Kit to cook 1 Salad and collect it in your inventory.",
    "craft_1_spring_seeds": "Craft Spring Seeds and have at least one in your inventory.",
    "go_to_bed": "Go to bed and start the next in-game day.",
    "go_to_coop": "Enter the Coop.",
    "go_to_bus_stop": "Reach the Bus Stop.",
    "go_to_backwoods": "Reach the Backwoods.",
    "go_to_pierre's_general_store": "Enter Pierre's General Store.",
    "go_to_marnie's_ranch": "Enter Marnie's Ranch.",
    "go_to_fish_shop": "Enter the Fish Shop.",
    "go_to_carpenter's_shop": "Enter the Carpenter's Shop.",
    "go_to_the_mines_2nd_floor": "Reach floor 2 of the Mines.",
    "go_to_the_mines_5th_floor_by_elevator": "Reach floor 5 of the Mines by elevator.",
    "go_to_the_mines_10th_floor": "Reach floor 10 of the Mines.",
    "chop_10_wood_with_axe": "Collect 10 Wood by chopping with the Axe.",
    "chop_20_wood_with_axe": "Collect 20 Wood by chopping with the Axe.",
    "forage_10_hay_with_scythe": "Cut grass with the Scythe and add 10 Hay to the farm's silo.",
    "quit_1_quest": "Cancel one active quest.",
    "take_1_quest_reward": "Claim the reward for one completed quest.",
    "complete_1_help_wanted_quest": "Complete one Help Wanted quest.",
    'complete_the_story_quest_"introductions"': 'Complete the story quest "Introductions".',
    'complete_the_story_quest_"getting_started"': 'Complete the story quest "Getting Started".',
    "clear_5_stone_with_pickaxe": "Use the Pickaxe to break rocks and collect 5 Stone.",
    "clear_30_debris_with_scythe_and_pickaxe_and_axe": "Clear 30 pieces of debris using the Scythe, Pickaxe and Axe.",
    "till_5_tile_with_hoe": "Till 5 soil tiles with the Hoe.",
    "fertilize_5_dirt_with_basic_retaining_soil": "Apply Basic Retaining Soil to 5 tilled tiles.",
    "fertilize_1_dirt_with_speed_gro": "Apply Speed-Gro to 1 tilled tile.",
    "sow_5_dirt_with_cauliflower_seeds": "Plant Cauliflower Seeds on 5 tilled tiles.",
    "sow_1_dirt_with_potato_seeds": "Plant Potato Seeds on 1 tilled tile.",
    "water_5_crop_with_watering_can": "Water 5 crops with the Watering Can.",
    "harvest_5_parsnip": "Harvest 5 Parsnips and collect them in your inventory.",
    "cultivate_and_harvest_1_garlic": "Grow and harvest 1 Garlic, then collect it in your inventory.",
    "pet_3_animal": "Pet 3 animals.",
    "pet_8_animal": "Pet 8 animals.",
    "open_1_deluxe_coop": "Open the animal door of 1 Deluxe Coop.",
    "fill_1_pet_bowl_with_watering_can": "Fill 1 pet bowl with the Watering Can.",
    "fill_1_feeding_bench_with_hay": "Fill 1 feeding bench with Hay.",
    "earn_50_friendship_with_1_cat": "Reach 50 friendship points with a cat.",
    "harvest_1_egg": "Pick up 1 Egg and collect it in your inventory.",
    "harvest_1_milk_with_milk_pail": "Use the Milk Pail to collect 1 Milk.",
    "harvest_3_milk_with_milk_pail": "Use the Milk Pail to collect 3 Milk.",
    "incubate_1_chicken_with_incubator": "Hatch 1 Chicken using the Incubator.",
    "ship_1_parsnip_with_shipping_bin": "Put 1 Parsnip into the farm shipping bin.",
    "purchase_5_beer": "Buy 5 units of Beer and collect them in your inventory.",
    "sell_5_parsnip_to_pierre": "Sell 5 Parsnips to Pierre.",
    "move_1_coop": "Move one existing Coop to a different tile on the farm.",
    "upgrade_to_copper_pickaxe": "Upgrade your Pickaxe to a Copper Pickaxe and collect it.",
    "break_5_geode": "Have 5 Geodes opened at the Blacksmith.",
    "purchase_joja_membership": "Buy a Joja Membership.",
    "purchase_minecarts_development_project": "Buy the Joja development project to repair the minecarts.",
    "upgrade_to_large_pack": "Buy the Large Pack backpack upgrade.",
    "build_1_big_coop": "Upgrade one existing Coop to a Big Coop.",
    "upgrade_farmhouse": "Upgrade the farmhouse.",
    "earn_100_friendship_with_elliott": "Reach 100 friendship points with Elliott.",
    "earn_200_friendship_with_harvey": "Reach 200 friendship points with Harvey.",
}


def task_goal(row, description):
    if row["name"] in GOAL_OVERRIDES:
        return GOAL_OVERRIDES[row["name"]]
    terms = (row["object"], row["tool"], "Pierre")
    for term in terms:
        if term:
            description = re.sub(rf"\b{re.escape(term)}\b", lambda _: term, description, flags=re.IGNORECASE)
    if row["family"] == "combat" and row["quantity"] > 1:
        target = f'{row["quantity"]} {row["object"]}'
        description = description.replace(target, target + "s", 1)
    return description


TASK_MECHANICS = {
    "produce_1_copper_bar_with_furnace": "Place the Furnace on a free tile. Load it with Copper Ore while carrying Coal, let it run, then interact to collect the finished bar.",
    "produce_1_refined_quartz_with_furnace": "Place a Furnace on a free tile. Load it with Quartz or Fire Quartz while carrying Coal, let it run, then interact to collect the finished product.",
    "cook_1_fried_egg_with_stove": "Use the stove to open the cooking menu. Click the recipe and transfer the dish to your inventory if it is held by the cursor.",
    "cook_1_salad_with_cookout_kit": "Place a Cookout Kit and interact with it to open the cooking menu. Select the dish and collect it in your inventory.",
    "go_to_bed": "Enter the bed and confirm the sleep prompt. The goal is registered when the next in-game day starts.",
    "quit_1_quest": "Open the journal, select an active quest and use its cancel control.",
    "take_1_quest_reward": "Open the journal, select a completed quest and click its reward.",
    "complete_1_help_wanted_quest": "Use the Help Wanted board to accept a request, then read its requirements in the journal. Complete those requirements before claiming the reward.",
    "complete_the_story_quest_\"introductions\"": "Check the journal for the current objective and any reward to claim after completing it.",
    "complete_the_story_quest_\"getting_started\"": "Check the journal for the current objective and any reward to claim after completing it.",
    "harvest_1_milk_with_milk_pail": "Select the Milk Pail and use it while facing an adjacent cow that is ready to milk.",
    "harvest_3_milk_with_milk_pail": "Select the Milk Pail and use it while facing an adjacent cow that is ready to milk. Each cow produces milk at most once per in-game day.",
    "incubate_1_chicken_with_incubator": "Place an Egg into the Coop's Incubator, keep room for a new animal and advance the in-game days until the chick hatches.",
    "ship_1_parsnip_with_shipping_bin": "Select the Parsnip and interact next to the shipping bin. Putting it into the bin is enough for this task.",
    "break_5_geode": "Talk to Clint at the Blacksmith counter and open the geode processing menu. Click a geode in your inventory, then click the anvil.",
    "purchase_1_chicken": "Select the animal in Marnie's purchase menu, choose its home on the farm screen and confirm the name.",
    "sell_1_chicken": "Open the chicken's animal management menu and confirm the sale there.",
    "build_1_big_coop": "Order the Big Coop upgrade from Robin's farm buildings menu, then select your existing Coop in the farm view. The upgrade takes two in-game nights. The task completes once the upgraded Coop exists on the farm.",
    "move_1_coop": "Use the move control in Robin's farm buildings menu. Select your existing Coop, then place it at a valid new spot.",
    "demolish_1_shipping_bin": "Use the demolition control in Robin's farm buildings menu and select the shipping bin on the farm screen.",
    "upgrade_farmhouse": "Arrange the upgrade with Robin, then allow construction to finish by advancing in-game days.",
}


def instruction(row, description, limit):
    goal = task_goal(row, description)
    title = goal.removesuffix(".")
    if row["family"] == "crafting" and row["tool"] is None:
        recipe = "Wild Seeds (Sp)" if row["object"] == "Spring Seeds" else row["object"]
        mechanic = (
            f"\nThe recipe key for this item is `{recipe}`. The recipe must be learned and its ingredients "
            "must be in your inventory. Close any open menu before crafting, then check the resulting stack.\n"
        )
    else:
        note = TASK_MECHANICS.get(row["name"])
        mechanic = f"\n{note}\n" if note else ""
    return f"""# StarDojo-Lite · {title}

You control the player character in a Stardew Valley episode. Use the first observation to locate your character and inspect the starting area and inventory.

**Task.** {goal}

## Rules
- **Drive the game with a program.** Use the Python client below. A program can read observations and submit actions in a loop.
- **One episode.** There is no reset or undo. The world pauses between commands. Stop submitting actions when `done` is true.
- **Action and time limits.** You have {limit} accepted commands. A valid command consumes a step even if it has no effect in the game. Polling the current observation does not consume a step. See the separate wall-clock limit below.
- **Use the public game client.** Base your play on the game's public observations and commands. Your program decides what to inspect, print or save from the client responses.
- The live game determines the score. No submission file is required.

## Scoring
You earn **1 point** if the StarDojo task evaluator registers completion within the episode, including on the last allowed action. A valid episode that ends without completion earns **0 points**.

## Client (`/app/game_client.py`)
```python
from game_client import GameClient

game = GameClient(request_timeout=45)
spec = game.spec()                          # interface settings and action grammar
print(spec["action_schema"], spec["max_steps"])
obs = game.observe()                        # current snapshot without spending an action
if not obs["done"]:
    view = obs["observation"]
    print(view["location"], view["position"], view["chosen_item"])
    game.save_image(obs, "/app/output/view.png")  # open this PNG to inspect the game screen

# Replace the example with an action chosen from the observation.
# if not obs["done"]:
#     obs = game.step("move 0 1", expected_step=obs["step"])  # one action, one updated snapshot
#     print(obs["step"], obs["done"], obs["steps_remaining"])
```

### Observations
Each snapshot contains one 1280 × 720 game frame in `observation["image_png_base64"]`. In the structured fields, `position` is an absolute tile coordinate `[x, y]` in `location`, with x increasing right and y increasing down. `surroundings` lists nearby tiles within three tiles of the player in each axis, clipped at map boundaries. Entries have absolute `position` and may include object, terrain, building, crop, debris, furniture or NPC labels. Use the game screen to inspect doors, the map, and menus.

`inventory` lists slots in order, with keys `Name` and `Quantity` (capitalized). Empty slots have null values. `chosen_item` gives the selected `index` and `currentitem`. `current_menu` shows its `type`, with `dialogues` and ordered `responses` (each with `responseText`) for dialogue, `shopmenudata` for normal shops, `animalsmenudata` for animal purchases and `itemsinchest` for chests when available. `health`, `energy` and `money` are numeric strings. `facing_direction`, `day`, `season` and `time` are strings. In-game `time` uses HHMM (for example, `"600"` means 06:00).

### Actions and feedback
| Command | Arguments and effect |
|---|---|
| `move DX DY` | Relative tile offsets, each −35 to 35. Close open menus with `exit_menu` before moving. With a menu open, a move spends one step and leaves you in place. The game may route to a nearby tile if the target is blocked. Read the actual position and location after moving. |
| `choose_item SLOT` | Select a zero-based inventory slot, 0–35. |
| `use DIRECTION` | Face the given direction and use the selected tool or item. Select it first. |
| `interact DIRECTION` | Face and interact with the adjacent object, NPC or doorway. This can harvest crops, open a shop or plant a selected seed on tilled soil. |
| `choose_option INDEX QUANTITY DIRECTION` | Choose a dialogue or shop option, or transfer items in an open chest. See the index rules below. |
| `menu_click X Y` | Click a visible control in the mine elevator, carpenter, animal purchase or management, naming, quest journal, bulletin board, cooking, geode-processing or letter menu. Use the updated screen between clicks. Use screenshot pixel coordinates from the top-left, X 0–1279 and Y 0–719. |\n| `craft RECIPE` | Use the exact English recipe key, which may differ from the item name. |
| `attach_item SLOT`, `unattach_item` | Attach an item from a zero-based slot (0–35) to the selected compatible tool, or detach it. |
| `open_map`, `open_journal`, `exit_menu`, `wait` | Open the map, open the quest journal, close a menu, or let the world advance briefly. |

For `use` and `interact`, directions are up 0, right 1, down 2 and left 3. For `choose_option`, the index range is 0–250 and quantity is 0–999. Index 0 closes the menu. In a dialogue, use one-based response numbers or index 1 to advance plain dialogue, with quantity and direction set to 0. In a shop, use one-based stock order to buy (direction 0, positive quantity). To sell a stack, use its one-based inventory slot (direction 1, quantity is ignored). For chest transfers, the native code passes through the index as a zero-based slot and requires a positive quantity. Direction 0 takes from the chest, and 1 puts from the inventory. Slot 0 is unavailable for chest transfers because index 0 closes the menu.
{mechanic}
`observe()` and `step()` return `observation`, `step`, `done`, `steps_remaining` and `time_left_s`. Check the new snapshot to see the effect of an action. `done` means the episode ended. The client does not return the score.

Pass the current `step` as `expected_step`. A rejected command or stale step raises `ValueError` without spending an action. If an action response is lost, call `observe()` before deciding what to do next.

"""


def build_task(name, env_id, row, reference):
    folder = TASKS / "stardojo" / name
    limit = schema.LIMITS[row["difficulty"]]
    description = row["name"].replace("_", " ").capitalize() + "."
    goal = task_goal(row, description)
    instance = {
        "schema_version": "game-instance/2.2", "protocol": "game-standard/2.2", "adapter_version": "1.0.0",
        "benchmark": "stardojo", "env_id": env_id, "family": row["family"], "seed": 0,
        "initial_state_sha256": schema.initial_binding(row), "engine_commit": schema.ENGINE_COMMIT,
        "engine_versions": schema.VERSIONS, "max_steps": limit, "difficulty": row["difficulty"],
        "capabilities": schema.CAPABILITIES, "observation_profile": schema.OBSERVATION_PROFILE, "metric_spec": schema.METRIC_SPEC,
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
    compose = compose.replace("    depends_on: [sim]",
                              "    depends_on:\n      sim:\n        condition: service_healthy")
    compose = compose.replace("    command: python3 /srv/server.py\n",
                              "    command: python3 /srv/server.py\n"
                              "    healthcheck:\n"
                              "      test: [CMD-SHELL, 'test -s /data/server.pid']\n"
                              "      interval: 1s\n"
                              "      timeout: 2s\n"
                              "      retries: 120\n")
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
    cfg = cfg.replace("}, \n  { source", "}, { source", 1)
    cfg = cfg.replace('  { source = "/data/replay.last.png", service = "sim" },',
                      '  { source = "/data/replay.last.png", service = "sim" },\n'
                      '  { source = "/data/stardojo-game.log", service = "sim" },\n'
                      '  { source = "/data/stardojo-mod.log", service = "sim" },')
    cfg = cfg.replace('description = "Follow the existing winning rule and reach its goal object."',
                      "description = " + json.dumps(goal))
    cfg = cfg.replace('"babaisai", "puzzle", "rule-manipulation"', '"stardojo", "stardew-valley"')
    cfg = cfg.replace('simulator = "babaisai"', 'simulator = "stardojo"')
    cfg = cfg.replace('family = "goto-win"', f'family = "{row["family"]}"')
    oracle = "full" if row["name"] in ORACLES else "none"
    cfg = cfg.replace('oracle = "full"', f'oracle = "{oracle}"').replace("2117382936", "0").replace("600.0", "900.0")
    cfg = cfg.replace('network_mode = "public"',
                      'network_mode = "allowlist"\nallowed_hosts = ' + json.dumps(HOSTS))
    cfg = cfg.replace("[environment]\n",
                      '[environment]\nnetwork_mode = "allowlist"\nallowed_hosts = '
                      + json.dumps(HOSTS) + "\n", 1)
    cfg = cfg.replace("[verifier]\n",
                      '[metadata.honour]\nstricter = "Use only the public game client to operate or inspect the session. '
                      'Do not access saves, native simulator controls, task setup, evaluator internals, reference traces, '
                      'prior runs or another agent’s episode."\n\n[verifier]\n', 1)
    if oracle == "none":
        cfg = cfg.replace('oracle = "none"', 'oracle = "none"\noracle_evidence = "No reference trace is bundled for this Lite task."')
    put(folder, "task.toml", cfg)
    put(folder, "instruction.md", instruction(row, description, limit))
    put(folder, "README.md", task_readme(name, goal, row, oracle, base))
    if oracle == "full":
        put(folder, "solution/actions.json", json.dumps(ORACLES[row["name"]], indent=2) + "\n")
        put(folder, "solution/solve.sh", """#!/bin/bash
set -eu
cd /solution
python3 - <<'PY'
import json
from game_client import GameClient
game = GameClient(startup_timeout=90, request_timeout=45)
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
    path.write_text('schema_version = "game-suite/2.1"\nname = "stardojo-lite-v1.4.0"\n'
                    'version = "1.4.0"\ntier = "evaluation"\n'
                    'files_images = ["connection-files", "game-files", "stardojo-files"]\n\n' + "\n".join(rows))
    exported = ROOT / "game_first_exam/tests/benchmarks/stardojo/exported.toml"
    exported.parent.mkdir(parents=True, exist_ok=True)
    exported.write_text('[protocols]\nstandard = "game-standard/2.2"\n\n' +
                        "\n".join(row.split('benchmark = ')[0] for row in rows))
    print(f"Generated {len(rows)} StarDojo-Lite tasks")


if __name__ == "__main__":
    main()
