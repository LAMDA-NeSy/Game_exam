# Procgen · Starpilot

**Task.** Pilot your ship through the scrolling level, dodging obstacles and enemy fire.


This exam uses a native hard-distribution level. A successful run must complete the level.

## Observing and timing

You decide when to inspect the game. Each `step()` returns a frame with its result. Call `observe()` whenever you want to read the current frame without advancing the game. Your program can process every frame returned by `step()` and choose actions in a loop.

Every accepted `step()` advances your only scored episode, including `NOOP` and actions taken during debugging. The episode cannot be reset or undone.

Your **600-second wall-clock limit** starts when the exam session starts. Writing code, debugging, inspecting frames, waiting, and running your program all count. For the session deadline, check `time_left_s` or `deadline_utc` in `/run/rcb-limits/usage.json`.

## Rules

- Use the public GameClient to control a single episode. Reset and undo are unavailable.
- Each accepted action advances one frame, up to 1,000 actions. Stop when `done` is true.
- Your score is the total native game reward. Native level completion is recorded separately.
- Leave your main control script at `/app/output/gen.py`.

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

### Observations and actions

The observation contains a native 64×64 RGB PNG. `observe()` reads the image without stepping. The frame returned at a native episode boundary is the last pre-action image. Your program may read frames in a loop. Save and open a frame with the image viewer when you need to inspect it directly.

The action names from `spec()` are Procgen's native controls. Directional inputs include diagonals. `NOOP` advances the game with no button input. `D`, `A`, `W`, `S`, `Q` and `E` are game-specific buttons that may have no effect. Pass the latest observed `step` as `expected_step`.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
