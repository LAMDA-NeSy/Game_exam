# Coop Mining · Find a mining partner

Four miners pursue iron. Find the miner who can help you extract gold. Control one miner and earn as many points as possible within 1,000 actions. Your score is your cumulative reward divided by **433**, capped at 1. There are no resets.

## Rules

- Mine gray iron alone for 1 point. Yellow gold flashes after the first hit. It yields 8 points to each miner when a second distinct miner hits it within three steps.
- `MINE` fires a beam up to three tiles ahead. `NOOP` waits one step. `FORWARD`, `BACKWARD`, `STEP_LEFT` and `STEP_RIGHT` move relative to your facing. `TURN_LEFT` and `TURN_RIGHT` rotate in place.
- Each accepted action advances every miner by one step. Reading the view and planning leave the game paused. Stop sending actions when `done` is true.

## Client (`/app/game_client.py`)

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()                           # Legal actions and the score target
obs = game.observe()                         # Read without advancing the game
game.save_image(obs, "/app/output/view.png")  # Save the 88×88 egocentric view
if not obs["done"]:
    obs = game.step("MINE", expected_step=obs["step"])  # Syntax example
```

You can use NumPy and Pillow to process the view. Forward points toward the top of the PNG. `ready_to_mine` is 1 when the beam is charged. `reward` is the latest action's points and `native_return` is your cumulative score. Both are in `obs["observation"]`. You may use a loop to submit several actions in a single tool call. Read `observe()` again if you lose the response to an action.

## External material
Use only the materials already available in your container. Do not search for or download solutions, demonstrations, or policies. External network access is limited to the model API.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 3600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done.
