# prismhorn-spectrum-i01-standard

| | |
|---|---|
| Benchmark | PRISMHORN |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: PRISMHORN has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `prismhorn` / `game-agent` |
| Family / instance | `spectrum` / seed 42 |
| Oracle | `full` |
| Agent time budget | 160 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Ripen at least 12 blooms and unmake at least 7 blights in wave 1. Clear the wave, then buy SCRY, FORGE and at least one level of POTENCY at the Prism. The purchases cost 165 Light in total.

## Difficulty
The decision budget is 149.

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
