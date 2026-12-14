# Backorder Storehouse · warehouse

Complete all 36 orders in sequence on level 9 with a final score of at least 720. Full completion scores 1. Any other outcome scores 0.

## Rules and controls

There are six racks with six slots each. rack0 to rack5 switch your view. parcels lists the six labels on the current rack in order, null for delivered parcels. Remember where labels are. pick0 to pick5 select one parcel from the current rack or put it back by clicking the same slot. You have one hand. held shows its label. orders lists up to four upcoming labels. Match the first exactly including leading zeros. Select france, germany or italy to deliver to a dock. Correct deliveries earn 20 points. Wrong orders and wrong countries cost 10 and leave the parcel in hand. Each action advances one simulated second until completion. The native timer starts at 120 seconds.

Each parcel has a three-letter airport prefix. France uses CDG NCE LYS MRS TLS ORY BSL BOD NTE SXB LIL AJA BES BIA MPL CLY FSC RNS BIQ EGC LIG CFE LRH PUF LDE BVE EBU PGF BVA PIS. Germany uses FRA MUC DUS TXL HAM STR CGN HAJ SXF NUE LEJ BRE DRS DTM FMM FDH FKB FMO SCN PAD GWT RLG HHN LBC KSF HDF ERF MHG NRN. All other prefixes go to Italy.

## Client

Write and run a program using the public Python client. The game waits between calls. Each accepted request advances one decision. You have 109 decisions and cannot reset. Check `steps_remaining` and `time_left_s`. Stop on `done`.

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
You have 138 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
