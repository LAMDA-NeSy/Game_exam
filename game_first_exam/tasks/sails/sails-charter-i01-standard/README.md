# sails-charter-i01-standard

| | |
|---|---|
| Benchmark | Sails |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Sails has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `sails` / `game-agent` |
| Family / instance | `charter` / seed 42 |
| Oracle | `full` |
| Agent time budget | 80 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Complete these sales in order. Each step window and cash range is inclusive. Count decisions from 1, including travel. The entire hold must match immediately before the sale. Sell the named good using its -99 order. The cash check comes immediately after that sale. Other trades are allowed. A sale only counts toward the next open contract. Missing its deadline ends the voyage. The observation shows delivery_steps for completed sales and due for the next deadline. 1. Steps 5-7, port 1. Sell 15 Cotton from a hold of 15 Cotton, 46 Wheat. Cash after sale 2043-2063. 2. Steps 8-10, port 7. Sell 78 Wheat from a hold of 78 Wheat. Cash after sale 2843-2863. 3. Steps 11-13, port 1. Sell 1 Spices from a hold of 1 Spices. Cash after sale 3542-3562. 4. Steps 17-19, port 8. Sell 12 Tools from a hold of 12 Tools, 45 Wheat. Cash after sale 2897-2917. 5. Steps 23-25, port 7. Sell 99 Wheat from a hold of 105 Wheat. Cash after sale 3819-3839. Visit at least 9 distinct ports overall. After the contracts, finish at port 4 with 4121-4131 cash and exactly 6 Wheat.

## Difficulty
The decision budget is 30.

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
