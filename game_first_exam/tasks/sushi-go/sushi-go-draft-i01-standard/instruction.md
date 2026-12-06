# Sushi Go!

**Task.** Draft at a three-seat table, with two opponents contesting the same scoring sets. Control seat 1 and win the match with the game client.

## Rules

- Use a Python program to play one match against built-in opponents. There is no reset.
- A native win scores 1. A draw, loss or unfinished match scores 0.
- Up to 160 accepted actions are allowed. A native win on the last allowed action still counts. No file submission is required.

## Client

```python
from game_client import GameClient

client = GameClient()
print(client.spec())  # Action format and budget
result = client.observe()  # Read without advancing the game
view = result["observation"]
print(view)
# With a chosen ID from view["legal_actions"], call
# result = client.step(chosen_id, expected_step=result["step"])
```

## Observations

Seats, `round` and `tick` use zero-based native indices. `phase` names the current phase.
`hand` lists your current cards. `tableaus` gives the face-up played cards by seat for the current round.
`puddings` counts each seat's puddings across all rounds so far, and `scores` gives its running score.
Maki card labels include their icon count. Other players' current picks and hands are not supplied.

Each of three rounds, players choose from their hands together, reveal their selections and pass the remaining
hands clockwise. Tempura pairs score 5, sashimi triples 10, and dumplings score 1/3/6/10/15 for 1–5+.
Egg, salmon and squid nigiri score 1/2/3; wasabi triples the next nigiri used with it.
Chopsticks can be exchanged for a second pick on a later turn when listed as available.
Maki majorities score at round end (6 for most icons, 3 for second, splitting ties).
At game end puddings score +6 for most and −6 for fewest, splitting ties; two-player games omit the penalty.
Total score determines the winner, with puddings used to break score ties.

## Actions and feedback

Submit the string `id` of an entry in `legal_actions`. The `label` describes that choice.
IDs apply only to the current decision. Each accepted `step` makes one choice and returns the next
observation after any intervening native opponent actions. Read the legal list again before choosing.
If a request fails, call `observe()` to check the current step before resubmitting. Invalid actions do not advance play.

Stop when `done` is true. At native termination the observation shows `scores` and `results` for every seat.
Your win is `WIN_GAME` at index `seat`. A budget stop can set `done` before a native result is available.

## External material
Use only the materials already available in your container. Do not search for or download solutions, demonstrations, or policies. External network access is limited to the model API.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done.
