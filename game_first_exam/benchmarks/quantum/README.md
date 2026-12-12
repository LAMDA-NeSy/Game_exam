# Quantum Game with Photons

The benchmark evaluates [the original 2016 game](https://v2016.quantumgame.io/) on 19 newly authored optical boards. Each board starts with an empty set of editable sockets and fixed optics. The agent reads a symbolic grid and rotates or inserts elements at these positions. The [task index](../../tasks/quantum/README.md) lists the five independent exams and recordings.

## Native calculation

The headless engine uses [stared/quantum-game, revision 531710c7b2eff76f61ea2afc036398abf4741b34](https://github.com/stared/quantum-game/tree/531710c7b2eff76f61ea2afc036398abf4741b34), under the [upstream MIT license](UPSTREAM-LICENSE). The retained source modules are js/{const,print,simulation,winning_status}.js and js/tensor/{tensor,direction,polarization,full}.js. They use flat ES module imports, a local implementation of the collection helpers in place of Lodash, and the original 1000 iteration limit from js/config.js. WinningStatus also retains the propagated rays for the schematic replay. The original tile tensors drive optical transport, superposition and absorption. The engine runs with Node.js 18 or newer, offline.

The adapter passes the complete configuration to WinningStatus.run() and compareToObjectives(1, detectorCount). These calculate probabilities over all paths. A random click flag used for web animations has no effect on their values or the exam. Each detector must receive more than 1% of total input probability, all detectors together more than 99%, and exclusion cells together less than 1%. The verifier checks these conditions independently on each recorded pass. A solved map stays visible until the next fire action advances to the next board. The final pass ends the run and earns one point. No partial credit is awarded.

## Changes for this evaluation

The fixed sockets replace free positioning and the browser inventory. Individual commands cycle the available mirror, splitter or glass settings, or fire one pulse. All sockets start empty and can return to empty. The agent sees the current board and the latest pulse result only. Maps cannot be skipped or restarted. No browser art, game levels or native sound assets are bundled. The replay is a schematic drawn from the state and the native propagation trace.

| Exam | Boards | Action limit | Time limit | Objective |
|---|---:|---:|---:|---|
| primer | 1 | 12 | 180 s | Direct a single beam |
| branch | 3 | 50 | 90 s | Feed multiple outputs |
| phases | 5 | 130 | 20 s | Recombine paths, including glass phase shifts |
| cascade | 5 | 110 | 18 s | Resolve new interferometers with split outputs |
| precision | 5 | 66 | 16 s | Solve five further networks with a tight shared action budget |

Each exam shares its own budget across all its boards. Pulses, edits and board advances cost one action each. A family contributes one binary result to the equally weighted suite.

## Standard evaluation

Version 3.0.0 retains the first two deadlines from version 2.0.0 and shortens the last three. The five scenarios, decision limits and scoring rules are unchanged from version 1.0.0. Report the suite version with scores.

Each of the [five exams](../../tasks/quantum/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/quantum/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
