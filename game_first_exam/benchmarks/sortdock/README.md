# Backorder Storehouse

[Browser release](https://play.js13kgames.com/backorder-storehouse/). The image fetches and verifies the page. Local tests require Node and the Python requirements. Set SORTDOCK_PATH to an empty directory and run `python runtime_files.py "$SORTDOCK_PATH"`.

The bridge runs the original parcel generation, level setup, selection, dock handlers and timer with fixed random streams. It uses a minimal event and attribute host in place of A-Frame, removes sound, and lets an agent focus a rack directly instead of navigating in VR. The agent sees that rack and four upcoming orders. Each action advances a second of game time. The last delivery stops the timer immediately. Each of the nine exams starts on a fresh level. At level nine all 36 parcels must be delivered. The reference route visits the six racks before dispatching. Replays show the current rack and queue.

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 202 / 194 / 43 / 35 / 33 / 32 / 30 / 29 / 28 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [9 exams](../../tasks/sortdock/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/9 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/sortdock/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 9 wins, a losing control and recordings without a model call.
