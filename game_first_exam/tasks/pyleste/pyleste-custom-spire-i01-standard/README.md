# pyleste-custom-spire-i01-standard

| | |
|---|---|
| Benchmark | Pyleste |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Pyleste has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `pyleste` / `game-agent` |
| Family / instance | `custom-spire` / seed 3 |
| Oracle | `none` — No shipped reference solution: room solutions were replay-verified offline against the pinned emulator (see the benchmark README). |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Climb a frozen custom spire room (a spring and a chain of balloons) in Pyleste.

## Difficulty
Describe this game's task-specific difficulty in its README.

## Reference solution
See `solution/`.

## Verification
See `tests/grade.py`.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
