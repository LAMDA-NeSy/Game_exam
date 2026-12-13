# hotproperty-resupply-i01-standard

| | |
|---|---|
| Benchmark | Hot Property |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Hot Property has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `hotproperty` / `game-agent` |
| Family / instance | `resupply` / seed 42 |
| Oracle | `full` |
| Agent time budget | 180 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Take the 240-litre bucket from the supply truck. Extinguish at least 10 fires and collect at least 300 litres from the river. Finish with at least 90 HP and at most €5 million lost.

## Difficulty
The decision budget is 112.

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
