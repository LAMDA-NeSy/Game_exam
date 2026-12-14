# Sails · Outpost trading

[Original game](https://play.js13kgames.com/sails/). For local tests install Node and the Python requirements and run `python runtime_files.py "$SAILS_PATH"` with SAILS_PATH set to an empty directory. Docker verifies the published page at build time.

These exams isolate outpost trading. The bridge invokes the original outpost inventory and pricing code before sprite creation and the quantity and confirmation logic before drawing. Fixed market seeds, a five-commodity filter, at least three listings per port, direct travel, full price visibility and batch orders replace free sailing, encounters and the interactive menu.

The two introductory scenarios use a minimum cash target, a final port, a required number of stops and an empty hold. Later scenarios add ordered deliveries. Each delivery uses an ordinary sale with its own turn window, pre-sale manifest and post-sale cash interval. A batch sells at most 99 units even if more remain in the hold. A missed window ends the voyage.

The verifier checks a digest of the starting quotes and independently reconstructs purchases, sales, inventories, visits and contract timing from the submitted commands. The simulator still invokes the native JavaScript market handler. Reference routes were constructed on fixed outposts and checked by replay. The schematic video shows stock, prices and cargo, plus the next deadline on contract voyages.

## Standard evaluation

Version 7.0.0 sets the agent deadlines to 140 / 120 / 120 / 48 / 46 / 44 / 42 / 40 / 38 / 36 / 34 / 32 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [12 exams](../../tasks/sails/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/sails/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
