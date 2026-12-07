# Black Box

Find the concealed balls by firing beams through the box, then mark and check a consistent placement. See the [native engine and packaging notes](../../benchmarks/rlp/README.md).

| Family | Board | Native parameters | Seed | Action budget | Oracle moves |
|---|---|---|---:|---:|---:|
| `compact` | 5×5 | `w5h5m3M3` | 92381604 | 64 | 4 |
| `classic` | 16×16 | `w16h16m10M16` | 34208917 | 320 | 15 |
| `variable` | 20×20 | `w20h20m13M22` | 79655381 | 420 | 20 |

Black Box 1.3.0 uses a 900-second wall-clock budget for each board.
The two larger boards have more probe ports and a wider set of possible
ball placements.

## Frozen-code evaluation

Run the two-stage evaluation with a native Harbor agent profile. The agent
sees the rules and client interface during authoring. After Harbor validates
and hashes `controller.py`, a second job runs it as an unprivileged
process with an empty external allowlist. The program receives the real puzzle
through the stock client. Each phase has 900 seconds and each attempt uses
one episode. `frozen-report.json` links both jobs and reports native
completion, submission failures, and execution timeouts.

```bash
python game_first_exam/benchmarks/blackbox/frozen.py \
  --profile configs/harbor/codex-deepseek-high.json --attempts 4 \
  --output /tmp/opencode/blackbox-calibration
```

The profile reads `OPENAI_API_KEY` as a DeepSeek API key. The authoring phase
uses the model API hosts from the selected profile.

Four attempts per board with Codex 0.167.1 and `deepseek-flash` at high
reasoning effort produced these outcomes.

| Board | Solved | No valid submission | Execution timeout | Program exited unsolved |
|---|---:|---:|---:|---:|
| 5×5 | 2 | 2 | 0 | 0 |
| 16×16 | 0 | 2 | 1 | 1 |
| 20×20 | 0 | 2 | 0 | 2 |

All 12 authoring sessions reached the deadline. The isolated verifier accepted
six submissions and Harbor then executed them. The two 5×5 wins took 24 and
19 actions. On 20×20, two programs probed all 80 ports before exiting without a
solution.

## Interactive and reference runs

```bash
harbor run --game-suite blackbox --standard --list
harbor run --game-suite blackbox --standard -c configs/harbor/oracle.json --plugin game_harbor:GameRecords
```
