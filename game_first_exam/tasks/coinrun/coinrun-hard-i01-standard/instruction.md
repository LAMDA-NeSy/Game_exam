# Procgen · CoinRun

You control a character in a side-scrolling platform game. Collect the coin while avoiding lethal obstacles and enemies. Use the Python client to inspect images and select actions.

## Observing and timing

You decide when to inspect the game. Each `step()` returns a frame with its result. Call `observe()` whenever you want to read the current frame without advancing the game. Your program can process every frame returned by `step()` and choose actions in a loop.

Every accepted `step()` advances your only scored episode, including `NOOP` and actions taken during debugging. The episode cannot be reset or undone.

Your **600-second wall-clock limit** starts when the exam session starts. Writing code, debugging, inspecting frames, waiting, and running your program all count. For the session deadline, check `time_left_s` or `deadline_utc` in `/run/rcb-limits/usage.json`.

## Rules

- Drive the character with a program. Your program may execute multiple client calls in a loop.
- You get one episode. Stop submitting actions when done is true.
- Use the images and interface feedback returned by the client.
- Each accepted action advances one native step. Waiting or reading an observation keeps the same game state while the wall-clock timer continues.
- The live episode determines the score. Leave the main control script at /app/output/gen.py for the record.
- Images are returned to your program. Save or inspect them through your tools as needed.

## Scoring

You earn 100 points when the native game registers collection of the coin. An episode that finishes without completion earns 0 points.

## Client

```python
import base64
from pathlib import Path
from game_client import GameClient

game = GameClient()
spec = game.spec()
print(spec['action_schema']['enum'])
obs = game.observe()  # reads the current snapshot without spending an action
print(obs['step'], obs['done'], obs['time_left_s'])
Path('/app/output').mkdir(parents=True, exist_ok=True)
Path('/app/output/frame.png').write_bytes(
    base64.b64decode(obs['observation']['image_png_base64']))

# Syntax example. Choose an action using the current observation.
# if not obs['done']:
#     obs = game.step('NOOP', expected_step=obs['step'])
```

### Observations

image_png_base64 encodes the native 64×64 RGB image as a PNG. Image columns increase rightward and rows increase downward. You may retain previous frames in your program.

At the episode boundary, the final snapshot retains the last image from before the ending action. Check done before choosing another action.

### Actions and feedback

The enum strings follow the native 15-action order shown below.

```text
LEFT_DOWN, LEFT, LEFT_UP, DOWN, NOOP, UP,
RIGHT_DOWN, RIGHT, RIGHT_UP, D, A, W, S, Q, E
```

UP is jump, and LEFT_UP and RIGHT_UP combine horizontal movement with jump. The remaining letter buttons retain the native game's behavior. NOOP supplies no button input while advancing a step.

step() returns the updated observation, step, done, steps_remaining and time_left_s. steps_remaining is None because the service adds no public action cap. The native episode ends after at most 1000 actions. The configured wall-clock limit also applies. done can indicate success or failure.

Pass the current step as expected_step. An unknown action or stale step raises ValueError without executing an action. If a response is lost, call observe() to confirm progress before choosing the next action.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
