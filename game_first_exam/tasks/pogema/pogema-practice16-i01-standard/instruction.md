# POGEMA · 16-role navigation

Write one Python controller for 16 roles on a 16×16 grid. Practice on up to 64 different layouts and submit one controller for ten unseen layouts.

## Rules

- Save your code at `/app/output/policy.py`. Submit a nonempty UTF-8 source file of at most **8,192 bytes**. Saving it locally alone does not register it.
- Define `Policy()` and `act(self, obs)`. Each role runs its own instance, remembers only its own history and has no message channel. Every new game starts with fresh instances.
- You can register a candidate immediately and replace it until the deadline. Registration checks its size and calls it once on a synthetic local view. A rejected update preserves the previous candidate. Early finish or the end of your session seals the last registered candidate. An empty submission scores zero.
- During the timed window you can run any practice index from 0 to 63 repeatedly. There is no limit on the number of practice games. Starting a new one replaces the active practice game. It runs automatically. Practice code and candidate registration are independent.
- The evaluator runs the sealed code automatically on all ten formal maps after your session. Each game ends after 64 steps or when all roles arrive. You cannot change code or request feedback between formal games.

## Client (`/app/game_client.py`)

```python
from pathlib import Path
from game_client import GameClient

game = GameClient()
raw = Path("/app/output/policy.py").read_bytes()
assert 1 <= len(raw) <= 8192, len(raw)
source = raw.decode("utf-8")
print(game.request("/candidate", {"source": source})["candidate_sha256"])
print(game.request("/practice", {"index": 0, "source": source}))
print(game.status())  # poll again later for the completed practice result
```

Use `game.request("/stop", {})` to stop a practice game. After registering your final version, call `game.request("/finish", {})` to seal it early. Status includes the candidate digest, `sealed`, remaining seconds and the most recent practice game's index, state and steps. A stopped or completed practice game also reports arrived, ISR and CSR. No rehearsal result enters the grade.

## Scoring

The primary score is the mean ISR over ten formal games. In each game ISR is the number reaching their own goals divided by 16. CSR is 1 when all 16 arrive and 0 otherwise. Arrived roles disappear. Arrivals on step 64 count. A policy execution error or invalid action scores zero for that game.

## Role observations

Each call to `act` receives one `3×11×11` nested list in `[channel][row][column]` order. The role is at `[5][5]`. Rows increase down and columns increase right.

- `obs[0]` has 1 for obstacles and 0 elsewhere. The native border is an obstacle and the padding beyond it can contain zeros.
- `obs[1]` has 1 at cells occupied by a role, including the current role.
- `obs[2]` contains one 1 for this role's goal. Either axis of a goal outside the window is clipped to the edge, so an edge marker may indicate a goal farther away.

The local tensor is the role's only input. The coding agent can read practice summaries through the client.

## Actions

Return one integer from `act`. Use `0` to wait, `1` for up, `2` for down, `3` for left and `4` for right. All active roles choose from views of the same pre-step state. The native engine processes their moves in its fixed priority order. A move into an obstacle or a cell still occupied when it is processed leaves the role in place.

Role code runs in a restricted Python interpreter. Initialization and each decision have a 0.5-second execution limit and an 8 MB allocation limit. The guest cannot access files, the network, the real clock or packages installed by the coding agent.

## External material
Use the documented practice client and your own policy. Report external material used. Network access follows the run configuration.

Additional rules for this task (stricter than the above): Use only the documented client calls for the live game. Do not probe undocumented endpoints or search for the frozen seed, hidden maps, other roles' observations, reference solutions, task-specific trained policies, private scores, or evaluation recordings. You may test general policies offline on independently created examples. Use package registries only when the run's allowlist permits them.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator (`sim`) and `policy` run in containers of their own and do not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

Your practice, coding and registration share this wall-clock budget. Check the trial clock in /run/rcb-limits/usage.json. On expiry the last registered candidate is sealed. All ten formal games use a separate execution budget after your session ends.
