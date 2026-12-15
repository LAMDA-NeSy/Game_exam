# Halite

The standard task runs 20 consecutive native matches from Kaggle commit
`5a4a7282b5d49fca7eb72efac00aa3781ec780ec`. The installer verifies the source checksums.
A coding agent writes a controller and drives one GameClient session. It can adapt
between matches. No agent code runs inside the simulator. The single session shares
one wall clock, one attempt and up to 2,400 decisions. There is no agent reset.

## Native game and series

The first 10 maps use two seats and the last 10 use four. Each opponent uses
Kaggle's random policy. Each map runs until native end, seat 0 elimination or
120 turns. On each boundary the service commits a result and, unless the series
is over, returns a fresh opening. The outer step increases monotonically.
The observation's match number, local step, target, last result and completed
count supplement the engine state. The spectator video shows the active map
and cumulative points. The trusted ledger retains every match's closing values.

## Scoring and calibration

The metric `net_deposit_score` is the sum of clipped match credits divided by 20,
also when only some matches finish. A match earns
`clip((bank - 5000) / (target - 5000), 0, 1)`. The source of bank is entry 0 of
the native player array. The engine's elimination penalty can be negative even
when a player has a positive balance. Ship cargo only contributes upon deposit.
Binary success and `win` denote full credit, independently of native ranking.

The contiguous schedule uses seeds 101 through 120 without discarding early endings.
Before model tests we calibrated one greedy planner with fleet caps 16, 12, 10,
14, 18 and 8 in that order. On each map we stopped at the first closing balance
of at least 20,000, or took the best of those six caps. Each frozen target is
the resulting balance rounded down to 1,000 and capped at 20,000. The reference
planner uses those calibrated fleet caps. These are attainable thresholds on
published maps, not estimates of optimal performance or held-out generalization.

See the [frozen schedule](../../tasks/halite/README.md). List the task with
`harbor run --game-suite halite --standard --list`. Run
`bash game_first_exam/tests/benchmarks/halite/verify_harbor.command` for the
reference policy, an idle control and recordings. Older single-match demos
illustrate the previous suite, which required outright wins.
