# StarDojo-Lite · Craft Spring Seeds and have at least one in your inventory

You control the player character in a Stardew Valley episode. Use the first observation to locate your character and inspect the starting area and inventory.

**Task.** Craft Spring Seeds and have at least one in your inventory.

## Rules
- **Drive the game with a program.** Use the Python client below. A program can read observations and submit actions in a loop.
- **One episode.** There is no reset or undo. The world pauses between commands. Stop submitting actions when `done` is true.
- **Action and time limits.** You have 200 accepted commands. A valid command consumes a step even if it has no effect in the game. Polling the current observation does not consume a step. See the separate wall-clock limit below.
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
| `menu_click X Y` | Click a visible control in the mine elevator, carpenter, animal purchase or management, naming, quest journal, bulletin board, cooking, geode-processing or letter menu. Use the updated screen between clicks. Use screenshot pixel coordinates from the top-left, X 0–1279 and Y 0–719. |
| `craft RECIPE` | Use the exact English recipe key, which may differ from the item name. |
| `attach_item SLOT`, `unattach_item` | Attach an item from a zero-based slot (0–35) to the selected compatible tool, or detach it. |
| `open_map`, `open_journal`, `exit_menu`, `wait` | Open the map, open the quest journal, close a menu, or let the world advance briefly. |

For `use` and `interact`, directions are up 0, right 1, down 2 and left 3. For `choose_option`, the index range is 0–250 and quantity is 0–999. Index 0 closes the menu. In a dialogue, use one-based response numbers or index 1 to advance plain dialogue, with quantity and direction set to 0. In a shop, use one-based stock order to buy (direction 0, positive quantity). To sell a stack, use its one-based inventory slot (direction 1, quantity is ignored). For chest transfers, the native code passes through the index as a zero-based slot and requires a positive quantity. Direction 0 takes from the chest, and 1 puts from the inventory. Slot 0 is unavailable for chest transfers because index 0 closes the menu.

The recipe key for this item is `Wild Seeds (Sp)`. The recipe must be learned and its ingredients must be in your inventory. Close any open menu before crafting, then check the resulting stack.

`observe()` and `step()` return `observation`, `step`, `done`, `steps_remaining` and `time_left_s`. Check the new snapshot to see the effect of an action. `done` means the episode ended. The client does not return the score.

Pass the current `step` as `expected_step`. A rejected command or stale step raises `ValueError` without spending an action. If an action response is lost, call `observe()` before deciding what to do next.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

Additional rules for this task (stricter than the above): Use only the public game client to operate or inspect the session. Do not access saves, native simulator controls, task setup, evaluator internals, reference traces, prior runs or another agent’s episode.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **3 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The wall-clock budget starts with your session and includes waiting for the game and running tools. At the cutoff the episode is graded as it stands. Use `deadline_utc` and `time_left_s` in `/run/rcb-limits/usage.json` to plan around the agent deadline. The client's clock starts at the first `observe()` or accepted action, whichever comes first. `spec()` does not start that clock.
