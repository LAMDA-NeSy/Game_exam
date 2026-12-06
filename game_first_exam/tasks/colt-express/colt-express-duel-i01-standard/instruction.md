# Colt Express

**Task.** Plan a five-round heist against one bandit on the shortest train. Control seat 0 and win the match with the game client.

## Rules

- Use a Python program to play one match against built-in opponents. There is no reset.
- A native win scores 1. A draw, loss or unfinished match scores 0.
- Up to 250 accepted actions are allowed. A native win on the last allowed action still counts. No file submission is required.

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
`hand` contains your action card types. `characters`, `bullets_left` and `loot_types` are indexed by seat.
`train` lists cars by `id`, each with player seats inside and on the roof, the Marshal flag and loot types in
each location. Loot values and opponent hands are hidden. `planned` gives the current action queue;
a face-down entry shows `{"card": "hidden"}`. `round_schedule` and `turn_type` use the native round-card
turn names, and `hidden_turn` identifies a face-down programming turn.

During planning, play an action card or draw up to three cards. The schedule can include face-down,
double or reverse turns. In execution, the queue resolves in order. Legal choices can specify the target,
destination or loot type. A card with no valid effect is skipped by the engine. The Marshal makes bandits
in his car move to the roof and adds a bullet card. Shooting adds a bullet to an opponent's deck and
counts toward a $1,000 top-shooter bonus. Punching can displace an opponent and make them drop loot.
Gems are worth $500, strongboxes $1,000 and purses vary. The native result includes bonuses and breaks
score ties by fewest bullets received.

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
