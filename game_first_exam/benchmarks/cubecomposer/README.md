# Cube Composer

David Peter's [Cube Composer](https://david-peter.de/cube-composer/) is a single-player puzzle about composing functions over columns of colored cubes. This suite runs the original compiled transformations against 19 new levels. It replaces the browser controls with an action-stepped programming interface.

## Native code and provenance

- The [source revision](https://github.com/sharkdp/cube-composer/tree/83e5b66b05bd66b6ece56fd1b484f8cc73e136b1) documents the transformation rules in `src/Transformer.purs` and `src/Levels/Chapter0.purs` through `Chapter4.purs`.
- `upstream.cjs` contains the compiled transformer functions and transformation menus extracted from the publisher's [PureScript 0.11.6 build](https://david-peter.de/cube-composer/dist/main.js), SHA-256 `1d0fba559f402f1d72622435f260a9de43a2f4f5b62158b89fa3a087f42086e2`. See [the MIT notice](UPSTREAM-LICENSE). Original level data, frontend, artwork and tracking code are excluded.
- `list.cjs` supplies only the list, tuple, color and equality operations needed by the extracted functions. `engine.cjs` passes each wall through the selected compiled function. In a local comparison, all 26 menu entries across chapters 0–4 produced the same results as the publisher's bundle on 100 generated walls each. Two names share their behavior and some entries recur across chapters. The suite exposes 22 IDs.
- Node.js runs inside the simulator with no npm packages or game downloads. All levels are fixed. The Python spectator draws current and target walls from the same state used for scoring.

## Progression

| Family | Levels | Walls per level | Decisions | Seconds |
|---|---:|---:|---:|---:|
| primer | 1 | 1 | 18 | 180 |
| stacks | 3 | 1 | 64 | 120 |
| paired | 5 | 2 | 105 | 24 |
| sprint | 5 | 2 | 85 | 21 |
| precision | 5 | 3 | 35 | 18 |

Each wall is a list of bottom-to-top strings, from left to right. All current walls, targets and available operations for the active level are public. Each action applies one function to every current wall. The level advances only on simultaneous exact matches. Multiple walls, per-level menus drawn from several chapters, sequential advancement and decision limits are benchmark extensions. A breadth-first search over joint wall states checked reachability and the tight final budget.

The original program editor is restricted to append and undo. An undo on an empty program, selecting an inactive function, or producing a stack over 16 cubes tall costs one decision and leaves all walls unchanged. Completed levels cannot be revisited. A new level starts with a fresh program. The time and action budgets apply to the whole exam.

## Scoring

Each task awards one point on full completion, zero otherwise. Every family has equal weight. The simulator stores the action number and a digest of every matched set of walls. The isolated verifier checks these against the ordered target digests and confirms that the final match occurred on the last action. The oracle sequences live only in task solutions. The [task index](../../tasks/cubecomposer/README.md) links to each frozen task.

## Standard evaluation

Version 3.0.0 retains the first two deadlines from version 2.0.0 and shortens the last three. The five scenarios, decision limits and scoring rules are unchanged from version 1.0.0. Report the suite version with scores.

Each of the [five exams](../../tasks/cubecomposer/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/cubecomposer/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
