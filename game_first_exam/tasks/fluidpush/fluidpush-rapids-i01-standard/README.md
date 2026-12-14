# fluidpush-rapids-i01-standard

| | |
|---|---|
| Benchmark | Push Back |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Push Back has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `fluidpush` / `game-agent` |
| Family / instance | `rapids` / seed 42 |
| Oracle | `full` |
| Agent time budget | 119 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
On board 5, keep count at least 292 after every action. Pass every checkpoint at the indicated step. Step 7 needs gap <= 214, count >= 292, center x in [79,88] and center y in [28,34]. Step 10 needs gap <= 213, count >= 430, center x in [92,100] and center y in [28,34]. Step 13 needs gap <= 212, count >= 430, center x in [96,104] and center y in [28,34]. Step 15 needs gap <= 210, count >= 438, center x in [103,107] and center y in [29,33].

## Difficulty
The decision budget is 15.

## Reference solution
The oracle replays a route through the public client.

## Verification
The verifier checks the sealed episode and the game-specific metrics.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
