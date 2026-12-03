# POGEMA · 4-role navigation

Guide 4 roles to their individual goals in an 8×8 grid. Write one Python policy that each role runs independently.

## Rules

- Save `/app/output/policy.py` as a nonempty UTF-8 source file of at most **8,192 bytes**. Check the byte count with `wc -c /app/output/policy.py`. The first successful upload seals the source for the episode. An upload rejected for size does not advance the game or seal the source.
- Define `Policy` with a zero-argument constructor and `act(self, obs)`. Each role has its own policy instance and may keep private state between calls. Role policies cannot exchange messages or read each other's state.
- Play one live episode with no reset. The game waits for a valid advance request. Stop when `done` is true. The episode ends when every role has arrived, after 64 native steps, or when run time, policy failure, or your session ends play.

## Scoring

A role earns one arrival when it first reaches its goal, then leaves the grid. **ISR** is the number of roles that arrived divided by 4. **CSR** is 1 if all 4 arrive and 0 otherwise. If play ends early, arrivals from completed steps still count, including arrivals on step 64.

## Client (`/app/game_client.py`)

```python
from pathlib import Path
from game_client import GameClient

source = Path("/app/output/policy.py").read_bytes()
if not 1 <= len(source) <= 8192:
    raise ValueError(f"Policy is {len(source)} bytes. The maximum is 8192.")
game = GameClient()
game.request("/policy", {"source": source.decode("utf-8")})  # seals the policy
state = game.observe()                                      # reads progress
while not state["done"]:
    state = game.step("advance", expected_step=state["step"])  # one native step
```

`spec()` describes the public interface. `observe()` and a successful `step()` report `step`, `done`, `time_left_s` and `observation["tick"]`. The public observation contains only the tick. Use `observe()` to recover the current step after a lost response or a stale step error. Read the session time from `/run/rcb-limits/usage.json`.

## Role observations

Each call to `act` receives one `3×11×11` nested list in `[channel][row][column]` order. The role is at `[5][5]`. Rows increase down and columns increase right.

- `obs[0]` has 1 for obstacles and 0 elsewhere. The native border is an obstacle and the padding beyond it can contain zeros.
- `obs[1]` has 1 at cells occupied by a role, including the current role.
- `obs[2]` contains one 1 for this role's goal. Either axis of a goal outside the window is clipped to the edge, so an edge marker may indicate a goal farther away.

The role receives this tensor as its only game input. The coding agent sees public progress through the client. Role views, maps, images, rewards and final scores are unavailable through the public client.

## Actions

Return one integer from `act`. Use `0` to wait, `1` for up, `2` for down, `3` for left and `4` for right. All active roles choose from views of the same pre-step state. The native engine processes their moves in its fixed priority order. A move into an obstacle or a cell still occupied when it is processed leaves the role in place.

The role policy runs in a restricted Python interpreter. The source is initialized on the first advance, then each role's decision is evaluated separately. Each evaluation has a 0.5-second budget and an 8 MB interpreter allocation limit. Role code has no access to the host filesystem, network, real clock or packages installed in the coding-agent container. A policy that fails to initialize or return a valid action ends play at the last completed native step.

## External material
You may use the public client and general-purpose libraries. Network access follows the run's configuration. Report the external material you used. Solve this task using the live episode and your own policy.

Additional rules for this task (stricter than the above): Use only the documented client calls for the live game. Do not probe undocumented endpoints or search for the frozen seed, hidden maps, other roles' observations, reference solutions, task-specific trained policies, private scores, or evaluation recordings. You may test general policies offline on independently created examples. Use package registries only when the run's allowlist permits them.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator (`sim`) and `policy` run in containers of their own and do not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
