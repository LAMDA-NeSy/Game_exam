# Backorder Storehouse · nightshift

Adapter scheduling variant, level 9. Deliver all 36 parcels for 720 points with at most 22 rack changes. Meet every dispatch window. Respect dock spacing. Avoid all 2 dock closures. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

You start at rack 0 with one free hand. rack0 to rack5 focus a rack. parcels lists its six slots in order, null for delivered parcels. pick0 to pick5 take a parcel from this rack. Click the same slot to put it back. held gives its label. Match the entire label including leading zeros. Select france, germany or italy to dispatch. Each correct delivery earns 20 points. A wrong order or country costs 10 and leaves the parcel in hand. Each action spends one simulated second until the last dispatch, which stops the 120-second native clock immediately.

Native sequence (levels 1 and 2). Remember labels as you inspect racks. orders previews up to four labels. Only the first may be dispatched.

Adapter scheduling variant (levels 3 through 9). You receive the complete fixed manifest, with one row per order in original sequence. Each row is [label, rack, slot, earliest, latest]. You may dispatch any of the first four remaining labels shown in orders. The adapter places your chosen visible order first for the native dock check. A successful dispatch removes just that order, preserving the relative order of all others and bringing the next waiting order into view. A rejection leaves the queue unchanged.

For scheduling, count all actions starting at 1. Dispatch each order on an action number between earliest and latest inclusive. Each actual change of rack increments switches. Never exceed switch_limit. Selecting the current rack spends one action without adding a switch, so you can wait. For two successive deliveries to the same country, even with other countries in between, the difference between their action numbers must be at least dock_gap[country]. A closure [country, first, last] in closures prohibits dispatch there on actions first through last inclusive. Picking is unrestricted by these times. deliveries records [zero-based manifest index, dispatch action]. A timing or switch violation is permanent and appears in violation. Native play continues, but the exam requires all deliveries, the full score and no violation.

Each parcel has a three-letter airport prefix. France uses CDG NCE LYS MRS TLS ORY BSL BOD NTE SXB LIL AJA BES BIA MPL CLY FSC RNS BIQ EGC LIG CFE LRH PUF LDE BVE EBU PGF BVA PIS. Germany uses FRA MUC DUS TXL HAM STR CGN HAJ SXF NUE LEJ BRE DRS DTM FMM FDH FKB FMO SCN PAD GWT RLG HHN LBC KSF HDF ERF MHG NRN. All other prefixes go to Italy.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 104 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

```python
from game_client import GameClient

game = GameClient()
spec = game.spec()
state = game.observe()
print(spec["action_schema"], state["observation"])
# Syntax example only. Use the latest step number for each action.
if not state["done"]:
    state = game.step("rack1", expected_step=state["step"])
    print(state["step"], state["done"], state["observation"])
```

Requests including JSON escaping must fit 4096 bytes. After a lost response, call `observe()` before sending another command.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 130 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
