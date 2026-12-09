# StarDojo-Lite

Clear 30 debris with scythe and pickaxe and axe.

## Rules

Use the game client from a program in `/app`. Each accepted command uses one of 50 actions. The world pauses between commands. This episode has no reset. The game scores 1 when its task evaluator records completion, and 0 otherwise.

## Client

```python
from game_client import GameClient

game = GameClient()
state = game.observe()
game.save_image(state, "/app/output/view.png")
print(state["step"], state["observation"]["location"])
# Syntax example. This executes one action.
state = game.step("move 0 1", expected_step=state["step"])
print(state["done"], state["steps_remaining"], state["time_left_s"])
```

Read the latest observation before continuing after a lost response. Stop when `done` is true.

## Observations

Each state includes a 1280 × 720 game image, player position in tiles, facing, health, energy, money, inventory, current item, date, time, active menu and nearby tiles. Tile coordinates are absolute. Positive X points right and positive Y points down. The screenshot can be saved using the client.

## Actions

| Command | Arguments |
|---|---|
| `move DX DY` | Relative tile offsets, each from −35 to 35 |
| `choose_item SLOT`, `attach_item SLOT` | Inventory slot 0–35, starting at zero |
| `use DIRECTION`, `interact DIRECTION` | Up 0, right 1, down 2, left 3 |
| `choose_option INDEX QUANTITY DIRECTION` | Menu index starting at 1, or 0 to close. Use quantity 0 when irrelevant. Direction 0 buys or takes and 1 sells or puts. |
| `craft RECIPE` | English recipe name. Some recipe names differ from the resulting item name. |
| `open_map`, `exit_menu`, `unattach_item`, `wait` | No arguments. Waiting advances the game briefly. |

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **3 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
