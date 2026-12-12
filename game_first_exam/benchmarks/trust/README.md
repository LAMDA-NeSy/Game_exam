# The Evolution of Trust

This suite uses the repeated game in [Nicky Case’s The Evolution of Trust](https://ncase.me/trust/). The five challenges, deterministic incidents, policy commitments and score targets were designed for Game Exam.

## Native execution

[PD.js](https://github.com/ncase/trust/blob/6ec45d73befdb922bd40654dd1c1c903a953562f/js/sims/PD.js) is the author's source at commit `6ec45d73befdb922bd40654dd1c1c903a953562f`, with trailing whitespace removed. The upstream [CC0 dedication](UPSTREAM-LICENSE) accompanies this module. The suite uses no website, sprites, sounds or third-party browser libraries.

Node loads this file once per episode. The bridge disables UI subscriptions and calls `PD.playOneGame` with an independent native opponent per match. Each round runs the original decision, error, payoff and memory updates. The two draws used for errors are fixed according to the public one-based mistake schedule. The threshold is 0.5 and each scheduled mistake draws 0.25, otherwise 0.75. No other random draws occur for these opponents. Agent and rival scores sum the payoffs returned by the engine. The spectator visualizes the resulting public moves.

## Tasks

| Family | Rounds per match | Matches | Seconds | Decisions |
|---|---:|---:|---:|---|
| accord | 8 | 1 | 150 | Direct play against Copycat, with score and cooperation quotas |
| repair | 12 | 1 | 75 | Direct play against Detective, with the required CD, CC, CC sequence in rounds 7–9 |
| league | 14 | 4 | 22 | One shared last-pair policy |
| noise | 16 | 5 | 20 | One two-pair policy under mistakes by both sides |
| summit | 24 | 7 | 18 | One three-pair policy across different incidents, including repeated opponents |

The public state includes all fixtures and thresholds. In direct play an action chooses the next move. For a policy, the two possible actions assign C or D to the next unseen history key. The policy never receives the opponent ID, absolute round, or future flips as part of the key. Previously assigned keys stay locked. All matches advance in sync until a new entry is needed. With memory length k, the upper bound on decisions is the sum of 4^i for i from 0 through k, including the opening move.

## Evaluation

All matches must finish and satisfy their individual score and mutual cooperation minima. The repair sequence is an additional requirement. The terminal reward is one on success and zero otherwise. Each family has equal weight. The verifier recomputes payoffs and mutual cooperation counts from the simulator's realized histories and checks policy consistency, timing, completion and task conditions. It trusts the isolated simulator for the opponent moves. The native game has no equivalent binary benchmark score.

See the [task index](../../tasks/trust/README.md) for the frozen instances and replays.

## Standard evaluation

Version 3.0.0 retains the first two deadlines from version 2.0.0 and shortens the last three. The five scenarios, decision limits and scoring rules are unchanged from version 1.0.0. Report the suite version with scores.

Each of the [five exams](../../tasks/trust/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/trust/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
