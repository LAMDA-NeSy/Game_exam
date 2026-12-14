# fluidpush-inlet-i01-standard

| | |
|---|---|
| Benchmark | Push Back |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Push Back has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `fluidpush` / `game-agent` |
| Family / instance | `inlet` / seed 42 |
| Oracle | `full` |
| Agent time budget | 125 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
On board 2, keep count at least 391 after every action. Pass every checkpoint at the indicated step. Step 5 needs gap <= 194, count >= 391, center x in [86,92] and center y in [163,169]. Step 10 needs gap <= 194, count >= 391, center x in [87,93] and center y in [162,168]. Step 13 needs gap <= 191, count >= 391, center x in [87,93] and center y in [162,169]. Step 16 needs gap <= 189, count >= 391, center x in [87,90] and center y in [166,169].

## Difficulty
The decision budget is 16.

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
