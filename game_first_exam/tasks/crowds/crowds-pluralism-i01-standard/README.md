# crowds-pluralism-i01-standard

| | |
|---|---|
| Benchmark | The Wisdom and/or Madness of Crowds |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: The Wisdom and/or Madness of Crowds has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `crowds` / `game-agent` |
| Family / instance | `pluralism` / seed 41615 |
| Oracle | `full` |
| Agent time budget | 180 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Select up to 115 of 248 delegates. Pass all 6 meetings of 58 motions each.

## Difficulty
Up to 118 decisions. Use one selection for all meetings. Each option gives a zero-based person ID. The observation's `meetings` lists meetings, each containing one or more motions. Each motion lists five signed, one-based person numbers. A positive entry +k supports the motion if person k-1 is selected. A negative entry -k supports it if person k-1 is unselected. For example, -3 supports the motion exactly when person 2 is unselected.

A motion passes when both viewpoints reach the listener at a two-fifths threshold, so exactly two or three of the five speakers must support it. Every motion in a meeting must pass for that meeting to count. The score is the fraction of complete meetings passed.

Use `pick N` to toggle option index N from 0 to 247. This is the index in `options`. The selection `chosen` starts empty. Selecting beyond `budget` consumes a decision without changing it. Submit once with `run` to evaluate the entire plan and end the episode. Without submission the score is zero. Full credit requires passing every meeting.

## Reference solution
The oracle uses the public client. The isolated verifier checks the result against native metrics.

## Verification
See `tests/grade.py`.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
