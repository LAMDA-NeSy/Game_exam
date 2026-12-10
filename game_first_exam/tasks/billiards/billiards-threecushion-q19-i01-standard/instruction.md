# Billiards · Three-cushion · question 19

**Task.** Play one stroke with the cue ball. Use the cushions to reach the second object ball.

## Rules

- Use the Python client to read the table and submit your shot. You may read it repeatedly without spending the shot.
- You have one accepted stroke on this table. The stroke runs until the balls settle; stop when `done` is true. The table has no reset or practice shot.
- The live shot is your submission. No file submission is required.

## Scoring

Earn up to 3 proximity points by reaching the second object ball after the cue ball has hit three cushions. Once the native proximity condition is active, the closest recorded center distance to the second object ball determines the points. At most 2 ball radii earns 3 points, over 2 and at most 3 earns 2, over 3 and at most 4 earns 1. No qualifying approach earns 0. A target ellipse earns 1 point for each listed ball whose final center is inside or on its boundary. This question's scoring maximum is 4. The primary score is the total divided by 4 and capped at 1. A primary score of 1 marks full success.

## Client (`/app/game_client.py`)

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()           # geometry and valid action pattern
scene = game.observe()      # current positions and remaining shot count
print(spec["geometry"], scene["observation"])

def submit(angle, power, side, vertical, elevation):
    # Pass your chosen integer fields. This submits the only permitted stroke.
    obs = game.observe()
    if not obs["done"]:
        action = f"shoot {angle:08d} {power:07d} {side:+07d} {vertical:+07d} {elevation:07d}"
        return game.step(action, expected_step=obs["step"])
```

`observe()` and a successful `step()` return `step`, `done`, `steps_remaining`,
`time_left_s`, and `observation`. If a response is lost or an action is rejected,
call `observe()` before deciding what to do. A rejected action does not use the
stroke. `status()` reads just `step` and `done`.

### Observations

`spec()["geometry"]` gives `x_limit`, `y_limit`, `ball_radius`, and the
`pockets` list of center coordinates (empty on a carom table). Table dimensions
and coordinates use meters, with origin at the table center.
`observation` gives `paper`, `safety_task`, the `cue_ball` ID, and the
`balls` list. Each ball has `id`, `x`, `y`, and `on_table`. Use balls
still on the table when aiming. `target_zones` gives each ellipse as `x`, `y`,
`rx`, `ry`, and the eligible ball `ids`. `score` is null before a
stroke and shows the original point breakdown, `raw_points`, `max_points`,
`exam_fraction`, and `full_points` after a stroke.


On the carom table, 0 is white, 1 yellow, and higher IDs red.

### Actions

Send `shoot ANGLE POWER SIDE VERTICAL ELEVATION` with single spaces.

| Field | Integer range and meaning |
| --- | --- |
| `ANGLE` | 0–6283185 microradians. Zero points toward +x and increasing angles turn toward +y. |
| `POWER` | 1–5240000 in millionths of a meter per second. This is the cue-strike speed parameter. Tip offset and elevation affect the resulting velocity. |
| `SIDE`, `VERTICAL` | Signed tip offsets from -450001 to +450001 in millionths of a ball radius. Use the explicit sign and six digits. Positive values move the contact to the positive side and upward, respectively. The combined offset is limited to approximately 0.45 ball radii. |
| `ELEVATION` | 0–1256637 microradians above the table. Zero holds the cue level. |

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

Additional rules for this task (stricter than the above): Use the public game client and visible observations for interaction. You may model or search shots offline using visible information. Do not probe hidden endpoints or try to read protected simulator state, task assets, reference strokes, scoring evidence, or credentials. Do not modify the evaluation environment, its records, or its time and resource limits.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
