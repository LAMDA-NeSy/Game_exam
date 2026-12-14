# StarDojo-Lite · Crafting

**Task.** Use the kitchen stove to cook 1 Fried Egg and collect it in your inventory.

Use the stove to open the cooking menu. Click the recipe and transfer the dish to your inventory if it is held by the cursor. Leave space for the output before spending ingredients.

The offline [player manual](/app/game_manual.md) covers controls, menus, delayed effects and troubleshooting. Run `grep -n '^## ' /app/game_manual.md` or `grep -in 'cooking' /app/game_manual.md`. Reading it costs wall time only.

## Rules
- Control the player through the public Python client. You can submit commands one at a time or write a loop that checks each response.
- One episode, no reset or undo. Stop on `done`. No file submission is required.
- You have **30 accepted commands**. Each costs one step, even with no visible effect. Reads are free of action cost. The world pauses between commands. See Time limit for the two clocks.

## Scoring
Earn **1 point** when the game registers completion, including on the last allowed action. A valid episode ending without completion scores **0** even with partial progress. The client reports termination without a score.

## Client (`/app/game_client.py`)
```python
from game_client import GameClient

game = GameClient(request_timeout=45)
print(game.spec()["max_steps"])  # episode action limit
obs = game.observe()             # starts the service clock, costs no step
print(obs["step"], obs["done"], obs["steps_remaining"], obs["time_left_s"])
if not obs["done"]:
    view = obs["observation"]
    print(view["location"], view["position"], view["chosen_item"], view["current_menu"])
    game.save_image(obs, "/app/output/view.png")  # inspect this file

# Choose a command from the current view. One accepted call costs one step.
# if not obs["done"]:
#     obs = game.step("move 0 1", expected_step=obs["step"])
```

### Observations
Each snapshot includes one 1280 × 720 PNG, player state, `inventory`, `current_menu` and nearby `surroundings` within three tiles on each axis. Tile positions are absolute within the current area. Right increases x and down increases y. The open map reports `Map`. Inspect the screen for controls.

### Actions and feedback
Use `move DX DY` with relative offsets from −35 to 35. Close menus with `exit_menu` first. Check the actual destination. Use `choose_item SLOT` with a zero-based inventory slot, then `use D` for a tool or `interact D` for a neighboring target. Directions are 0 up, 1 right, 2 down, 3 left. See the manual for menu and crafting commands.

`step()` returns the same fields as `observe()`. Reuse the latest step. A rejected command or stale step raises `ValueError` without spending an action. If a reply is lost, observe again before retrying. Check the new frame and relevant fields before assuming success.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

Additional rules for this task (stricter than the above): Use only the public game client to operate or inspect the session. Do not access saves, native simulator controls, task setup, evaluator internals, reference traces, prior runs or another agent’s episode.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **3 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The wall-clock budget starts with your session and includes waiting for the game and running tools. At the cutoff the episode is graded as it stands. Use `deadline_utc` and `time_left_s` in `/run/rcb-limits/usage.json` to plan around the agent deadline. The client's clock starts at the first `observe()` or accepted action, whichever comes first. `spec()` does not start that clock.
