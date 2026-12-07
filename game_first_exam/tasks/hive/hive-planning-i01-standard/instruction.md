# Hive · Planning

You control the blue side (0) on an empty hex board. Surround the green side's (1) Queen on all six neighboring hexes before your own Queen is surrounded.

## Rules
- Use the Python client from a program. It can submit multiple actions in a loop. Save your main control script under `/app/output/`.
- No reset. Stop at `done`, after at most 250 accepted actions. Without an exclusive surround at the native end, the score is 0.
- Score 1 for a native win and 0 otherwise. The opponent plays automatically between your decisions.

## Client (`/app/game_client.py`)
```python
from game_client import GameClient

game = GameClient()
obs = game.observe()                    # Read the current decision without spending an action.
view = obs["observation"]
print(view["pieces"], view["reserve"], view["turns"])
print(view["legal_actions"][:3])        # Each entry contains an action "id" and a "label".
# obs = game.step(chosen_id, expected_step=obs["step"])  # Submit one currently legal string ID.
```

### Observations and actions
- Each `pieces` entry is `[x, y, side, piece_type]`. The coordinate system uses staggered rows. East and west change `x` by one. Neighbors in each adjacent row use `x-1` and `x` on even rows and `x` and `x+1` on odd rows. `reserve` and `turns` are indexed by side.
- Choose an exact ID from `legal_actions`. Examples of the format are `place_(0,0)_Ant`, `move_(0,0)_(1,0)` and `pass`. Each accepted action completes one turn. `pass` is listed only if there is no placement or move.
- Each side starts with one `Queen`, two `Spider`, three `Hopper` and three `Ant` pieces. Place the Queen by your fourth turn if possible. Until you place it, you cannot move pieces already on the board. The hive must stay connected. Pieces of either side count toward a surround.

`observe()` and `step()` return `observation`, `step`, `done`, `steps_remaining` and `time_left_s`.
The view's `outcome` is `win`, `loss` or `draw` at a native ending and `null` while play is ongoing.
Only your program receives these views. It can print or save the parts you need. If a step is rejected or its response is lost, call `observe()` before choosing your next action.

## External material
Use only the materials already available in your container. Do not search for or download solutions, demonstrations, or policies. External network access is limited to the model API.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done.
