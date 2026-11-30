# jericho-murdac-i01-standard

| | |
|---|---|
| Benchmark | Jericho |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Jericho has no privileged mode) |
| Simulator / robot | `jericho` / `game-agent` |
| Family / instance | `murdac` / seed 0 |
| Oracle | `partial` — solution/actions.json reaches native victory and 249 of 250 possible points. |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
You set out from a locked flint hut in the land of Murdac. Explore the land, overcome its obstacles, and earn a place among its heroes. This task uses [Murdac](https://www.ifarchive.org/if-archive/games/zcode/Murdac.z5) by Jonathan R. Partington; Z-code translation by Graham Nelson, Adam Atkinson and David Kinder, translation 1.111115 / Phoenix 1.04.

## Difficulty
A long classic adventure with navigation and interdependent item puzzles.

## Reference solution
The upstream Jericho reference wins in 304 submitted actions and scores 249/250. The story text prints 250 at the reference ending, but the primary metric uses the native Jericho API value of 249. The normal agent environment does not contain the reference.

## Verification
The separate verifier grades the trusted live final. See the [benchmark notes](../README.md) for the source, seed and metric semantics.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
