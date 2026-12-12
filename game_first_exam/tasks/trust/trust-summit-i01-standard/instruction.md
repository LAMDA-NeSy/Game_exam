# The Evolution of Trust · summit

Build one three-round policy for seven 24-round matches. Meet both targets in every match, including different mistake schedules for the same opponent. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

Choose `cooperate` (C) or `cheat` (D). Each realized pair in `matches[i].history` shows your move first. CC pays (2,2), CD (-1,3), DC (3,-1), DD (0,0). `flip_you` and `flip_rival` list one-based rounds in which that side's intended action is reversed. Both sides remember the realized moves.

Each match has a fixed opponent. tft starts C then copies your last move. tf2t plays D only after two or more consecutive Ds from you. all_d always chooses D. pavlov starts C, repeats its last realized move after your C and switches after your D. prober intends C,D,C,C, then copies your previous move if you played D in any of rounds 1-3, otherwise plays D forever.

With `memory=0`, each choice plays one round. Otherwise, commit the intended move for `next_key` once. The key is `start` on the first round, then the most recent `memory` realized pairs (all available if fewer), concatenated oldest first. The same `policy` applies in every match. A step locks one new key in match order. All matches advance together for as many rounds as the locked keys cover, possibly zero, stopping at the next missing key or at the end.

`completed_rounds` counts played rounds per match. After all `rounds`, each match must have your `score` at least `min_score` and its CC count `mutual` at least `min_mutual`, plus any stated recovery condition. The reward is 1 for meeting all conditions and 0 otherwise.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 85 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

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
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
