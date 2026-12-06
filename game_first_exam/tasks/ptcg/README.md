# PTCG

Pokemon TCG (PTCG) tasks for game_exam.

## Compatibility and deviations

- Only the native game engine (`gemelom/ptcg-engine`, pinned to commit `92c3cc4…`) is reused. PTCG-Bench's agents (RandomAgent, CharizardHeuristicAgent, ReActAgent, ReflexionAgent, and the memory/skill-evolution variants), LLM function-calling integration, and evaluation/weave tooling are **not** migrated.
- The two-player, turn-based game is reduced to a single-agent episode by fixing the opponent at construction (`opponent_policy: random`, a uniform choice over the legal actions the engine exposes; the engine ships no built-in opponent).
- The agent submits one native action index per own turn; the opponent's turns are auto-played by the adapter.
- The engine's RNG is seeded from the instance seed, but card-shuffle and coin-flip randomness is engine-internal and not exposed; `win` is the primary metric and the framework's `mean_primary_score` (win rate over frozen instances) aggregates a family rather than claiming a single-seed binary score.
- `solution/` is currently a smoke placeholder (a single action), not a winning oracle trajectory.

## Reference

- Engine source: `https://github.com/gemelom/ptcg-engine` (commit `92c3cc4fe85a26f102d7bb6b3e8be7678512d2e5`, version `0.1.0`).
- Benchmark wrapper (not migrated): `https://github.com/zjunet/PTCG-Bench`.
