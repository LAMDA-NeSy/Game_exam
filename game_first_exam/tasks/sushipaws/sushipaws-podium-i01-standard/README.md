# sushipaws-podium-i01-standard

| | |
|---|---|
| Benchmark | Sushi Paws |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Sushi Paws has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `sushipaws` / `game-agent` |
| Family / instance | `podium` / seed 42 |
| Oracle | `full` |
| Agent time budget | 200 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Finish the round in the top two. Eat at least 30 scoring sushi plates, reach 3,500 points and achieve a chain of at least 2.

## Difficulty
The decision budget is 301.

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
