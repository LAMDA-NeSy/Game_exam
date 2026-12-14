# Push Back · inlet

On board 2, keep count at least 391 after every action. Pass every checkpoint at the indicated step. Step 5 needs gap <= 194, count >= 391, center x in [86,92] and center y in [163,169]. Step 10 needs gap <= 194, count >= 391, center x in [87,93] and center y in [162,168]. Step 13 needs gap <= 191, count >= 391, center x in [87,93] and center y in [162,169]. Step 16 needs gap <= 189, count >= 391, center x in [87,90] and center y in [166,169]. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

Each input advances eight frames. Use wait or a string dx,dy such as 5,5. Each component is an integer from -7 to 7, with squared length from 1 through 64. The pointer travels by that vector each frame, starting three vectors behind the current green centroid. The 256 by 256 field uses a bottom-left origin, with x right and y up. Input acts on the fluid indirectly, and motion persists.

pixels lists visible green sample positions. count is their number. center is their rounded centroid. gap is the rounded Euclidean distance of the closest sample to goal. The current can move samples in unexpected directions. The game ends if all green pixels disappear or the native destination is reached.

On the first three single-target boards, meet the distance and marker thresholds together. On checkpoint boards keep the group above the required minimum count after every action and steer the rounded center through each indicated rectangle. All ranges include both endpoints. Each checkpoint is sampled immediately after its numbered action, counting from one. Entering a rectangle early does not lock in a pass. At that step, the gap, count and both center coordinates must meet the specified limits simultaneously. Missing a checkpoint or dropping below the survival minimum ends the attempt. A wait also counts as one action. The next_checkpoint field shows the next test as [step, maximum gap, minimum count, minimum x, maximum x, minimum y, maximum y].

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 16 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
state = game.observe()
print(spec["action_schema"], state["observation"])
# Syntax example only. Use the latest step number for each action.
if not state["done"]:
    state = game.step("5,5", expected_step=state["step"])
    print(state["step"], state["done"], state["observation"])
```

Requests including JSON escaping must fit 4096 bytes. After a lost response, call `observe()` before sending another command.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 125 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
