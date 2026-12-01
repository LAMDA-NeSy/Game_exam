# jericho-omniquest-i01-standard

| | |
|---|---|
| Benchmark | Jericho |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Jericho has no privileged mode) |
| Simulator / robot | `jericho` / `game-agent` |
| Family / instance | `omniquest` / seed 0 |
| Oracle | `full` |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
You awake in an unfamiliar forest clearing. Explore the surrounding world and complete the quest the story reveals. This task uses [OMNIQuest](https://www.ifarchive.org/if-archive/games/zcode/omniquest.z5) by Chris Barden and Chris Ethridge; Inform adaptation by Chris Barden, release 2 / 040127.

## Difficulty
A fantasy quest with multiple locations and item puzzles.

## Reference solution
The upstream Jericho reference wins in 78 submitted actions and scores 50/50. The normal agent environment does not contain the reference.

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
