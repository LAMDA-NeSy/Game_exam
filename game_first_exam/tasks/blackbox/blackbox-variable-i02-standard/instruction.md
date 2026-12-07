# Black Box · Variable ball count

Find the concealed balls by firing beams through the box, then mark and check a consistent placement.

## Rules

- Drive the game with Python. Your program may execute multiple actions in a loop.
- You have one 20×20 board, no reset, and at most 420 actions. Stop when `done` is true.
- The score is 1 for native completion and 0 otherwise. The live game is graded. No submission file is required.

## Client (`/app/game_client.py`)

```python
from game_client import GameClient

game = GameClient()
print(game.spec()["action_schema"])
obs = game.observe()  # Read the current snapshot without spending an action.
print(obs["step"], obs["done"])
print({k: v for k, v in obs["observation"].items() if k != "image_png_base64"})
game.save_image(obs, "/app/output/board.png")  # Optional 512×512 native board image.

# Example syntax only. Choose your own action from the current board.
# obs = game.step("probe 0", expected_step=obs["step"])
```

### Observations and actions

Coordinates are zero-based with `(0, 0)` in the top-left, x increasing right and y increasing down.

`ports` lists all edge ports clockwise from the leftmost top port, excluding corners. The index is the port number. A `null` entry is untested, `"H"` is a hit, `"R"` is a reflection, and matching integers indicate the two ends of a transmitted beam. A beam stops on a ball directly ahead and turns away from a ball diagonally ahead. At an entrance, an immediately deflected beam reflects. `marks` lists your current guesses as `[x, y]` pairs. `ball_range` gives the inclusive bounds on the number of guesses. `check_feedback` lists ports highlighted by the last rejected check.

`probe PORT` fires a beam. `mark X Y` toggles a guess. `check` asks the game to verify your current guesses. The game can highlight a counterexample and continue. A placement the engine accepts wins. A check requires a guess count in the displayed range.

Each accepted action advances once and returns one updated snapshot. Read `observation.native_status` for 1 (solved), 0 (ongoing) or -1 (native failure). An episode can also end at its budget, so check `done`. Use `steps_remaining` and `time_left_s` to track the limits. If a response is lost or the step number is stale, call `observe()` before acting again.

## External material
Use only the materials already available in your container. Do not search for or download solutions, demonstrations, or policies. External network access is limited to the model API.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done.
