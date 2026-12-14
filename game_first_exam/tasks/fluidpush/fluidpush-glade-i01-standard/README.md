# fluidpush-glade-i01-standard

| | |
|---|---|
| Benchmark | Push Back |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Push Back has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `fluidpush` / `game-agent` |
| Family / instance | `glade` / seed 42 |
| Oracle | `full` |
| Agent time budget | 149 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
On board 6, keep count at least 55 after every action. Pass every checkpoint at the indicated step. Step 4 needs gap <= 196, count >= 55, center x in [172,179] and center y in [147,154]. Step 8 needs gap <= 193, count >= 55, center x in [174,181] and center y in [138,145]. Step 12 needs gap <= 186, count >= 55, center x in [178,182] and center y in [127,131].

## Difficulty
The decision budget is 12.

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
