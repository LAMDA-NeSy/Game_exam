# Wander · relay

Start at crystal 0. No falls. Record ground contact with islands 1, 2, 3. Activate crystals 1, 2 in order. Finish standing on island 5. Use at most 1 hook casts. Finish with charge >= 50. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

Each decision holds keys for 18 native frames (0.30 seconds). Observation includes position and velocity as [x,y,z]. +y is up. Horizontal bearings 0..15 turn clockwise in 22.5 degree steps: 0 toward -z, 4 toward +x, 8 toward +z, 12 toward -x.

runN moves forward on bearing N. hopN also holds jump. Both release the hook. wait releases all keys. Ground speed is 320 units/sec and gravity is 800. Jump starts at 270 upward. Momentum persists in air. Release jump before the next hop.

aimK turns toward the native origin of island K and presses Shift to fire. topK aims higher on that island. Both use the native ray, which can miss or hit closer terrain. hold keeps the current hook. towN moves forward on bearing N while holding it. When no hook is active, hold and towN act like wait and runN. To fire again, first release the hook. Flight speed is 1024 and tether pull speed is about 800. Charge starts at 100 and drains at 16.67/sec on the hook, then refills at 12.5/sec. Flight counts toward the drain. The current anchor is shown, even before the tether pulls. Each aimK or topK started without an active hook counts as a cast.

islands rows are [id,minX,minY,minZ,maxX,maxY,maxZ], rounded collision bounds. Aim rays hit the actual mesh. platform is the current supporting island or -1. Your center stands 28 above the surface. landings records islands contacted on foot, including during a decision. crystals lists crystal centers indexed from 0. Passing within 64 units activates one. visited records the first activation of each crystal starting with your spawn. A fall below -2048 ends the attempt. You may activate intermediate crystals unless the goal specifies their order.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 31 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
state = game.observe()
print(spec["action_schema"], state["observation"])
# Syntax example only. Use the latest step number for each action.
if not state["done"]:
    state = game.step("run0", expected_step=state["step"])
    print(state["step"], state["done"], state["observation"])
```

Requests including JSON escaping must fit 4096 bytes. After a lost response, call `observe()` before sending another command.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 100 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
