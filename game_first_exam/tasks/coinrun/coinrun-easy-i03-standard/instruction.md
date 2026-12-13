# Procgen · CoinRun — Successive obstacles

You control a character in a side-scrolling platform game. The route includes successive obstacles.

**Task.** Use the Python client to inspect the game frames, choose movement and jump actions, and collect the coin.

## Observing and timing

You decide when to inspect the game. Each `step()` returns a frame with its result. Call `observe()` whenever you want to read the current frame without advancing the game. Your program can process every frame returned by `step()` and choose actions in a loop.

Every accepted `step()` advances your only scored episode, including `NOOP` and actions taken during debugging. The episode cannot be reset or undone.

Your **600-second wall-clock limit** starts when the exam session starts. Writing code, debugging, inspecting frames, waiting, and running your program all count. For the session deadline, check `time_left_s` or `deadline_utc` in `/run/rcb-limits/usage.json`.

## Rules

- **Control the character with a program.** Your program may read frames and act in a loop.
- **One episode.** Stop submitting actions when `done` is true. Reset and undo are unavailable.
- **Use the public observation.** Inspect the image and the feedback returned by the client. Images are returned to your program for you to save and inspect.
- **Action limit.** Each accepted action advances one native frame, including `NOOP`. The native episode ends after at most 1000 actions. The separate wall-clock budget is in **Time limit** below.
- Leave your main control script at `/app/output/gen.py`. Your score comes from the live episode.

## Scoring

Collecting the coin scores **100 points**. An episode that ends without collecting it scores **0 points**.

## Client (`/app/game_client.py`)

```python
from pathlib import Path
from game_client import GameClient

game = GameClient()
spec = game.spec()                            # public action schema and reset budget
print(spec["action_schema"]["enum"])
obs = game.observe()                          # read the current frame without acting
print(obs["step"], obs["done"], obs["time_left_s"])
if not obs["done"]:
    out = Path("/app/output")
    out.mkdir(parents=True, exist_ok=True)
    game.save_image(obs, out / "frame.png")    # open the saved image with a viewing tool

# Syntax example only. Choose the action from your observation.
# if not obs["done"]:
#     obs = game.step("NOOP", expected_step=obs["step"])
#     print(obs["step"], obs["done"])
```

### Observations

`observation["image_png_base64"]` contains one native 64×64 RGB frame encoded as PNG. Image columns increase to the right and rows increase down. You may retain previous frames. At native episode end, the returned image can be the frame immediately before the ending action.

### Actions and feedback

Use the 15 action names returned by `spec()`. `LEFT` and `RIGHT` move horizontally. `UP` jumps, and `LEFT_UP` and `RIGHT_UP` combine movement and jump. `NOOP` applies no button input while advancing the game. Reading a frame or waiting between requests spends no game actions and still uses wall-clock time.

`step()` returns the same fields as `observe()`: `observation`, `step`, `done`, `steps_remaining`, and `time_left_s`. `steps_remaining` is `None`; the native 1000-action limit still applies. `done` can indicate success or failure.

Pass the most recently observed `step` as `expected_step`. An unknown action or stale step raises `ValueError` without executing an action. If the response is lost, call `observe()` to check whether the game advanced before choosing another action.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
