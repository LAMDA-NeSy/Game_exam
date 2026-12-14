# ViZDoom · Deathmatch

**Task.** Earn as much native return as possible in a single-player arena. Monsters spawn during play. Move over supplies to collect them. Death ends the episode.

## Rules
- One episode, no reset or undo. Stop when `done` is true. At most 4200 game tics. See Time limit for the separate wall clock.
- Control the live game through the public Python client. You may loop over actions. Save the control scripts you run under `/app/output/`.
- The game advances only on actions, at 35 tics per game second. Each action holds its inputs for `tics` (positive integer, default 1). You get only the last snapshot. An episode end or deadline can cut an action short.

## Scoring
Each kill adds a monster-specific reward to the native return. The kill count alone does not determine your score.

The suite uses `R / (R + (7/3) * 6.40)`, where `R = max(0, native return)`. A return of 6.40 gives 0.30 (30 on a 100-point scale).

## Client (`/app/game_client.py`)
```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
print(spec["binary_buttons"], spec["delta_buttons"])
obs = game.observe()                       # spends no tics
print(obs["step"], obs["done"], obs["time_left_s"])
data = obs["observation"]
if data["frame_available"]:
    print(data["game_variables"])
    game.save_image(obs, "/app/output/view.png")

# Example only. This would spend one action and one game tic.
# if not obs["done"]:
#     obs = game.step("noop", expected_step=obs["step"], tics=1,
#                     deltas={"TURN_LEFT_RIGHT_DELTA": 3.0})
```

### Observations
When `frame_available` is true, `image_png_base64` holds one 320×240 first-person RGB PNG. Inspect the saved image or process it in code. `game_variables` gives `HEALTH`, `ARMOR`, `KILLCOUNT`, the current weapon ID (`SELECTED_WEAPON`) and its ammo (`SELECTED_WEAPON_AMMO`). A terminal observation may contain only `frame_available: false`.

### Actions and feedback
Join buttons from `binary_buttons` with `+` in the listed order. `SPEED` modifies movement. With `STRAFE`, turn buttons move sideways. Weapon selection depends on inventory and can take time. Movement and turning may initially be delayed.

Optional `deltas` apply every tic, even with `"noop"`. Supply finite numbers, with omitted axes defaulting to zero.

| Axis | Positive | Negative | Input per tic |
|---|---|---|---|
| `LOOK_UP_DOWN_DELTA` | Up | Down | Degrees, limited by pitch |
| `TURN_LEFT_RIGHT_DELTA` | Right | Left | Degrees |
| `MOVE_LEFT_RIGHT_DELTA` | Right | Left | Sideways movement input, affected by momentum and obstacles |

`"noop"` presses no buttons but spends tics. Both `observe()` and `step()` return the fields above and `steps_remaining` (always `None`). `step` counts accepted actions, not tics. `done` signals the end of play. Rewards and success are omitted.

Pass the latest `step` as `expected_step`. An invalid command or stale step raises `ValueError` without advancing play. If a reply is lost, call `observe()` before acting again.

## External material
You may read the public client and use general-purpose libraries. Network access follows the run's allowlist, including for package installation. Solve the task using the live episode. Do not access scenario assets or maps, hidden engine state, other game instances, or solutions, rollouts or trained policies specific to this task.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The wall-clock budget starts with your session and includes service startup, planning and tool execution. At the cutoff the episode is graded as it stands. Use the `deadline_utc` and `time_left_s` fields in `/run/rcb-limits/usage.json` to track the session deadline. The client's `time_left_s` counts from the first `observe()` or accepted action, whichever comes first. `spec()` and `status()` do not start that clock.
