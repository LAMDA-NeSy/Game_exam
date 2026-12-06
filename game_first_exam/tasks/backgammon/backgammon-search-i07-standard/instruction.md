# Backgammon

**Task.** Play classic backgammon with fifteen checkers per side against the strongest frozen search opponent. You control seat 0. Win the match through the client.

## Rules

- Play a single match against the built-in opponent. The game advances only on valid submissions, and there is no reset.
- A native win scores 1. A draw, loss or incomplete match scores 0.
- You can submit up to 1500 actions. An action that ends the native match at this limit still counts. No file submission is required.

## Client

```python
from game_client import GameClient

client = GameClient()
print(client.spec())                  # Protocol and action budget
result = client.observe()             # Read without advancing the game
view = result["observation"]
print(view["board"], view["legal_actions"])
# Call client.step(chosen_id, expected_step=result["step"]) with a listed ID.
```

## Observations

`board` is native ASCII with `x` for seat 0, `o` for seat 1 and dots for empty slots. For X, the top positions are 12 down to 1 from left to right, and the bottom positions are 13 through 24. O numbers positions in reverse. Digits in a stack indicate its size when it exceeds five. `Dice` shows the current roll, `Bar` lists captured checkers, and `Scores` counts borne-off checkers. Legal labels list checker moves using the moving side's point numbering, `*` for a hit and `Off` for bearing off. Doubles can require two consecutive submissions.

Bring all your checkers home and bear them off before the opponent. A lone opposing checker can be hit, and a checker on the bar must reenter before other checkers move. The engine rolls the dice and enforces legal moves and passes.

`seat` is your player index. `outcome` is null until the engine ends the match, then it is `win`, `draw` or `loss` from your seat's perspective.

## Actions and feedback

Submit one `legal_actions` entry's `id` as a string. `step` returns the same fields as `observe` after your move and any intervening opponent moves or dice rolls. Re-read the current legal list after every action. `done` also becomes true on budget exhaustion. If a request fails, read the latest observation before submitting again. Invalid actions do not advance the board.

## External material
Use only the materials already available in your container. Do not search for or download solutions, demonstrations, or policies. External network access is limited to the model API.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done.
