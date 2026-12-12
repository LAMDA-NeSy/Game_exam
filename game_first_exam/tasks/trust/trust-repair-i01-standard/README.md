# trust-repair-i01-standard

| | |
|---|---|
| Benchmark | The Evolution of Trust |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: The Evolution of Trust has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `trust` / `game-agent` |
| Family / instance | `repair` / seed 42 |
| Oracle | `full` |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Play 12 rounds against prober. Reach 20 points and 8 mutual cooperations. Round 7 must end CD after its error, and rounds 8 and 9 must both end CC.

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
