# stardojo-farming-02-clear-30-debris-with-scythe-and-pickaxe-and-axe-standard

| | |
|---|---|
| Benchmark | StarDojo-Lite |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: this suite uses an isolated game service) |
| Simulator / robot | `stardojo` / `game-agent` |
| Family / instance | `farming` / seed 0 |
| Oracle | `none` — No reference trace is bundled for this Lite task. |
| Agent time budget | 900 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4` |

## Task
Clear 30 debris with scythe and pickaxe and axe.

## Difficulty
Upstream difficulty is medium.

## Reference solution
This task has no bundled reference trace.

## Verification
The separate verifier reads the simulator's sealed native task completion record.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 2 | 2 GiB | 256 | no GPU | 3 GiB |
| `sim` | 3 | 3 GiB | 256 | no GPU | — |
| verifier (as `main`) | 2 | 2 GiB | no cap | no GPU | 3 GiB |

- GPU: not needed.
