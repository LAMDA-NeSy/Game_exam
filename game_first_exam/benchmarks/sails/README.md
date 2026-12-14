# Sails · Outpost trading

[Original game](https://play.js13kgames.com/sails/). For local tests install Node and the Python requirements and run `python runtime_files.py "$SAILS_PATH"` with SAILS_PATH set to an empty directory. Docker verifies the published page at build time.

These exams isolate outpost trading. The bridge invokes the original outpost inventory and pricing code before sprite creation and the quantity and confirmation logic before drawing. Fixed market seeds, a five-commodity filter, at least three listings per port, direct travel, full price visibility and batch orders replace free sailing, encounters and the interactive menu. Each family has a cash threshold, destination, stop count and exact delivery manifest. Replays show quotes, stock and cargo. Reference plans use beam search over native market transactions.

## Standard evaluation

Version 5.0.0 sets the agent deadlines to 140 / 120 / 34 / 31 / 29 / 27 / 25 / 23 / 21 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [9 exams](../../tasks/sails/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/9 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/sails/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 9 wins, a losing control and recordings without a model call.
