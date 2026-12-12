# The Evolution of Trust

Version 3.0.0 retains the original matches and scoring and reduces the time limit at each stage. Each exam has one fixed instance. The full objective earns 1, any other valid outcome earns 0. All five scores have equal weight.

| Exam | Goal | Decisions | Seconds | Reference |
|---|---|---:|---:|---|
| 1. [accord](trust-accord-i01-standard/) | Play 8 rounds against tft. Earn at least 17 points and cooperate together at least 7 times. | 8 | 150 | [Win](../../../docs/demos/trust/accord-win.mp4) |
| 2. [repair](trust-repair-i01-standard/) | Play 12 rounds against prober. Reach 20 points and 8 mutual cooperations. Round 7 must end CD after its error, and rounds 8 and 9 must both end CC. | 12 | 75 | [Win](../../../docs/demos/trust/repair-win.mp4) |
| 3. [league](trust-league-i01-standard/) | Build one last-pair policy that clears all four 14-round matches, meeting each score and mutual cooperation target. | 5 | 22 | [Win](../../../docs/demos/trust/league-win.mp4) |
| 4. [noise](trust-noise-i01-standard/) | Build one two-round policy for five 16-round matches with scheduled mistakes. Reach both targets in every match. | 21 | 20 | [Win](../../../docs/demos/trust/noise-win.mp4) |
| 5. [summit](trust-summit-i01-standard/) | Build one three-round policy for seven 24-round matches. Meet both targets in every match, including different mistake schedules for the same opponent. | 85 | 18 | [Win](../../../docs/demos/trust/summit-win.mp4) |

[Loss control](../../../docs/demos/trust/accord-loss.mp4) · [Engine and setup](../../benchmarks/trust/README.md)
