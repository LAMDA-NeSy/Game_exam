# sails-harbors-i01-standard

| | |
|---|---|
| Benchmark | Sails |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Sails has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `sails` / `game-agent` |
| Family / instance | `harbors` / seed 42 |
| Oracle | `full` |
| Agent time budget | 105 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Complete these sales in order. Each step window and cash range is inclusive. Count decisions from 1, including travel. The entire hold must match immediately before the sale. Sell the named good using its -99 order. The cash check comes immediately after that sale. Other trades are allowed. A sale only counts toward the next open contract. Missing its deadline ends the voyage. The observation shows delivery_steps for completed sales and due for the next deadline. 1. Steps 4-9, port 0. Sell 14 Cotton from a hold of 14 Cotton, 1 Spices. Cash after sale 2952-3192. 2. Steps 8-13, port 5. Sell 3 Spices from a hold of 3 Spices. Cash after sale 9327-9567. Visit at least 6 distinct ports overall. After the contracts, finish at port 2 with 1985-2105 cash and exactly 1 Gold, 14 Tools, 23 Wheat.

## Difficulty
The decision budget is 18.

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
