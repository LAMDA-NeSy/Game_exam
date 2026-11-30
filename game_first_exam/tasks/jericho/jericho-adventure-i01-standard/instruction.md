# Jericho: Adventure

You are at the end of a road by a small building, with woods and a stream nearby. Explore the cave, collect treasures, and reach the winning ending. The primary score is the final score reported by Jericho divided by its maximum of 350. Native victory is reported separately. The story starts with 36 points before you act.

## Play

Use `game_client.py` to play one live episode. There is no reset or extra action-count limit. A native win or game over, agent exit, or the wall-clock limit ends the episode. No file submission is needed.

```python
from game_client import GameClient

game = GameClient()
obs = game.observe()  # Reread the opening or most recent parser response without acting.
print(obs["observation"]["feedback"])
if not obs["done"]:
    obs = game.step("look", expected_step=obs["step"])  # Example command; returns the updated observation.
    print(obs["step"], obs["done"], obs["observation"]["feedback"])
```

Send one printable ASCII parser command of at most 198 characters per action. The grammar excludes `then`, commas, periods, semicolons and square brackets. `look` and `inventory` are actions; unknown commands go to the native parser and also count as actions. Interpreter controls such as save, restore, undo, restart and quit, as well as help and hints, are unavailable. Don't send more actions after `done` becomes true.

Some Jericho releases include walkthroughs in package data. Do not use those to solve the episode.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
