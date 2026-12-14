# FLYKT · horizon

Reach an exit tile on native level 3 without a single death. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

Positions and velocity use pixels and physics ticks. x, y give the hitbox center from the top left, with x increasing right and y increasing down. Gravity adds 0.14 to vy per tick. The hitbox is 12 by 18 pixels. terrain contains rows of 16-pixel tiles, from top to bottom. 0 is air, 1 a portal surface, 2 solid and portal resistant, 3 an exit and 4 spikes. Leaving the world or touching a spike ends the run.

Use a launch command while grounded. J means full, M medium and L low. Append the target angle in degrees from 5 through 175 in multiples of 5. Angles increase counterclockwise from right. J45 launches up and right. J90 launches vertically. The controller holds the native charge and angle keys, then releases and advances 12 ticks. It aims within about 2 degrees and targets charges 6.5, 4.25 or 2.1 respectively. Launch speed is roughly 85 percent of charge. An airborne launch command advances time without another jump.

Fire a portal by prefixing a multiple of 5 from 0 to 355 with A or B. For example B270 fires down. Portals travel at about 10.67 pixels per tick, attach only on the first tile hit if it is type 1, and replace the same letter. A shot advances 12 ticks. Once both portals exist, moving through one sends you out the other with redirected momentum. A and B show [x,y,facing] or null. flying lists [letter,impact x,impact y,ticks remaining,blocked]. cool is the remaining teleport cooldown. Use wait for 12 ticks or rest for 90 ticks. All actions stop immediately on death or exit.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 30 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
state = game.observe()
print(spec["action_schema"], state["observation"])
# Syntax example only. Use the latest step number for each action.
if not state["done"]:
    state = game.step("J75", expected_step=state["step"])
    print(state["step"], state["done"], state["observation"])
```

Requests including JSON escaping must fit 4096 bytes. After a lost response, call `observe()` before sending another command.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 194 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
