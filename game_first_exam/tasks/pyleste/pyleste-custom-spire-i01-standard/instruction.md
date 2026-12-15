# Pyleste · Pyleste-Custom-Spire

You control Maddy in a Celeste Classic room running on the native Pyleste emulator (30 frames per second). You control Maddy in a frozen custom room: a spring launch and a chain of balloons up a narrow shaft. Leave the room through the top edge before the frame budget ends.

**Task.** Use the Python client to read the room map and the live character state and submit one combined button action per native frame. Leave the room through the top edge (the character's y goes below -4) before the frame budget ends. The character starts ready at the room's spawn point; the native spawn animation is skipped as a fixed setup step.

## Rules
- **Drive the room with a program.** Use the Python client to read observations and execute actions. Your program may run many frames in a loop.
- **No reset or undo.** You get one episode. Stop submitting actions when `done` is true.
- **One action = one native frame.** Each accepted action advances the emulator by one 1/30 s frame. The native frame budget is 300 native frames (10 s of game time). The character dies on spikes or below the room and a death ends the episode as a failure.
- The service records your live episode and grades it. Leave your main control script at `/app/output/gen.py` for the record.
- **Nothing is put into your context automatically.** Observations come back as JSON in a Python dictionary. What you print, inspect and store is your code's decision.

## Scoring
You earn **100 points** if the character leaves the room through the top edge before the frame budget ends. A death, a frame-budget timeout or any other outcome earns **0 points**.

## Client (`/app/game_client.py`)
```python
from game_client import GameClient

game = GameClient()
spec = game.spec()                            # interface settings
print(spec["action_schema"]["enum"])          # the 15 combined button actions
print(spec["reset_budget"])                   # 0: no resets

obs = game.observe()                          # current snapshot without spending a frame
print(obs["step"], obs["done"])               # accepted frames so far and whether the episode ended
if not obs["done"]:
    data = obs["observation"]                 # map, objects and character state as JSON
    print(data["player"])                     # e.g. {'x': 8, 'y': 96, ...} (None after an ending)
    print(len(data["map"]), len(data["map"][0]))   # 16 16 tile rows

# Replace "right" with an action chosen from the observation.
# if not obs["done"]:
#     obs = game.step("right", expected_step=obs["step"])  # one native frame
#     print(obs["step"], obs["done"])
```

### Observations
`observation` is the native state serialized as JSON: `level_id`, `outcome` (`None` while running, `"exited"` or `"dead"` after an ending), `map` (16 rows of 16 PICO-8 tile ids: 0 empty, 32 terrain, 17 up spike, 27 down spike, 43 right spike, 59 left spike, 18 spring, 22 balloon, 23 crumble block, 1 spawn marker), `objects` (live entities as `{"type", "x", "y"}`, e.g. `balloon`, `spring`, `player_spawn`), and `player` (`None` after an ending; otherwise `x`, `y` in pixels from the room's top-left, `rem_x`/`rem_y` subpixel remainders, `spd_x`/`spd_y`, `grace`, `djump` remaining dashes, `dash_time`, `p_jump`, `dash_target_x`/`dash_target_y`). Tiles are 8 px; the room is 128×128 px; y grows downward.

### Actions and feedback
`step()` applies one combined PICO-8 button state for one native frame (1/30 s) and returns the next snapshot with the same fields as `observe()` (`observation`, `step`, `done`, `steps_remaining`, `time_left_s`). The 15 actions are `none`, `left`, `right`, `jump`, `jump_left`, `jump_right`, `dash`, `dash_left`, `dash_right`, `dash_up`, `dash_up_left`, `dash_up_right`, `dash_down`, `dash_down_left`, `dash_down_right` (a dash holds its direction for its 4 frames). `done` becomes true when the character leaves the room through the top edge (`outcome` `"exited"`), dies on a spike or in the pit (`"dead"`), or the frame budget ends. `steps_remaining` is `None` because the service adds no cap beyond the native frame budget. Pass the current `step` as `expected_step`; an unknown action or stale step raises `ValueError` without advancing the game.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
