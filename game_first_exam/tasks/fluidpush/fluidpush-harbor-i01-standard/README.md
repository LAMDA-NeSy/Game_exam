# fluidpush-harbor-i01-standard

| | |
|---|---|
| Benchmark | Push Back |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Push Back has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `fluidpush` / `game-agent` |
| Family / instance | `harbor` / seed 42 |
| Oracle | `full` |
| Agent time budget | 131 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
On board 10, keep count at least 103 after every action. Pass every checkpoint at the indicated step. Step 4 needs gap <= 162, count >= 103, center x in [100,107] and center y in [99,106]. Step 9 needs gap <= 148, count >= 103, center x in [104,111] and center y in [107,114]. Step 14 needs gap <= 131, count >= 103, center x in [111,115] and center y in [116,120].

## Difficulty
The decision budget is 14.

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
