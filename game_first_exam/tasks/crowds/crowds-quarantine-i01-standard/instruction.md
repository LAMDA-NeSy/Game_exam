# The Wisdom and/or Madness of Crowds · quarantine

Block the unwanted cascade while keeping required people informed. Remove up to 39 of 162 links. Meet every target across 12 cases on one network of 94 people.

## Rules and controls

Use one selection for all cases. People are numbered from zero. The public observation provides the original undirected `edges`, candidate `options` and per-case conditions. Each option removes one edge from the original graph. Removing edges can lower a remaining neighbor's adoption threshold in absolute terms.

Start from each case's `active` set. At each simultaneous round an inactive person with at least one neighbor adopts if the fraction of active neighbors is at least `fraction[0] / fraction[1]`. Adoption is permanent. Stop at stability or after `deadline` rounds. A case passes if all `required` people are active and all `protected` people are inactive. The score is the fraction of complete cases passed.

Use `pick N` to toggle option index N from 0 to 161. This is the index in `options`. The selection `chosen` starts empty. Selecting beyond `budget` consumes a decision without changing it. Submit once with `run` to evaluate the entire plan and end the episode. Without submission the score is zero. Full credit requires passing every case.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 42 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
state = game.observe()
print(spec["action_schema"], state["observation"])
# Choose a valid action string before advancing.
# state = game.step(action, expected_step=state["step"])
```

Requests including JSON escaping must fit 4096 bytes. After a lost response, call `observe()` before sending another command.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 180 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
