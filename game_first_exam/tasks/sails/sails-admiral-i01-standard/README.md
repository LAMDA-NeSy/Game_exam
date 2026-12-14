# sails-admiral-i01-standard

| | |
|---|---|
| Benchmark | Sails |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Sails has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `sails` / `game-agent` |
| Family / instance | `admiral` / seed 42 |
| Oracle | `full` |
| Agent time budget | 32 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Complete these sales in order. Each step window and cash range is inclusive. Count decisions from 1, including travel. The entire hold must match immediately before the sale. Sell the named good using its -99 order. The cash check comes immediately after that sale. Other trades are allowed. A sale only counts toward the next open contract. Missing its deadline ends the voyage. The observation shows delivery_steps for completed sales and due for the next deadline. 1. Steps 3-5, port 4. Sell 9 Tools from a hold of 9 Tools, 14 Wheat. Cash after sale 2190-2194. 2. Steps 8-10, port 2. Sell 17 Cotton from a hold of 17 Cotton, 56 Wheat. Cash after sale 1788-1792. 3. Steps 13-15, port 4. Sell 14 Tools from a hold of 14 Tools. Cash after sale 3314-3318. 4. Steps 19-21, port 5. Sell 1 Spices from a hold of 1 Spices. Cash after sale 5323-5327. 5. Steps 23-25, port 8. Sell 1 Gold from a hold of 1 Gold. Cash after sale 8944-8948. 6. Steps 29-31, port 4. Sell 3 Spices from a hold of 17 Cotton, 3 Spices, 63 Wheat. Cash after sale 7901-7905. Visit at least 9 distinct ports overall. After the contracts, finish at port 5 with 7419-7421 cash and exactly 12 Tools, 63 Wheat.

## Difficulty
The decision budget is 36.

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
