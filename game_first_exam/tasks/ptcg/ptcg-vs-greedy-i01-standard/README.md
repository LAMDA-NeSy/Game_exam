# ptcg-vs-greedy-i01-standard

| | |
|---|---|
| Benchmark | PTCG |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: PTCG has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `ptcg` / `game-agent` |
| Family / instance | `vs-greedy` / seed 1 |
| Oracle | `full` |
| Agent time budget | 1800 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Win a Pokemon TCG match against a fixed greedy opponent. Native defaults, seed 0, `random deck (from the preset pool)` mirror decks, 1000 native actions maximum, no reset. Source and dependencies are pinned in the instance and PTCG files image.

## Difficulty
Basic turn-by-turn card play.

## Reference solution
The offline reference is a smoke placeholder (a single action); it verifies reachability of the protocol, not optimality or model ability. A winning oracle trajectory is pending.

## Verification
The isolated verifier checks trusted simulator outcomes, native return, win flag, action count and instance binding. It does not replay the trajectory. The fingerprint covers the frozen decks and seed, not the engine's internal card-shuffle greedyness. The audit video is a text transcript, not an added agent observation.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
