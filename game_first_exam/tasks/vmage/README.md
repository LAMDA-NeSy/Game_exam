# V-MAGE

V-MAGE contains 34 frozen seed-0 game levels across RaceGame (9), FlappyBird (7),
Pong (3), SuperMario (10), and Tempest Run (5). The ranked exam selects 19
levels and reports separate scores for Standard and Practice then Test.

The instruction revision (ranked and practice 0.3.1, other suites 0.2.5)
clarifies controls, terminal screenshots and practice handoff. Mechanics,
budgets, weights and anchors are unchanged. Anchors use the previous Standard
instructions. Report runs under their own task digests and suite versions.

## Exam modes

**Standard.** Each selected level starts in its own isolated Harbor environment.
The agent gets the task rules, public screenshots and the standard action
client. A legal action advances the game synchronously. Each level has one
scored episode, no restart, and a 600-second agent wall-clock budget. Thinking
and tool execution consume this budget while the game waits for actions.

**Practice then Test.** Each game has one 600-second practice agent session.
The practice client opens only the practice levels listed below. The agent can
start as many fresh episodes as fit in the session. Each start closes the prior
episode and returns its native score and end reason. The practice client shares
one clock across all episodes, starting at the first episode. Harbor counts
all agent time, including time before the first episode.

At the end of practice the host collects flat regular files from
`/app/output/strategy/`. It accepts `.py`, `.md`, `.txt`, and `.json` files
with simple names, up to 64 directory entries and 512 KiB of accepted files
per game. Each formal task receives a fresh copy at `/app/practice_strategy/`
and may proceed with an empty export. Only the corresponding game's export
is transferred. Each formal level uses the standard client, a new isolated
episode, a fresh 600-second agent budget, and one scored attempt. Practice
episodes serve as feedback for the agent. The formal episode supplies the score.

| Game | Standard levels and weights | Practice pool | Formal levels and weights |
| --- | --- | --- | --- |
| RaceGame | L4 15%, L7 20%, L8 30%, L9 35% | L7 | L8 30/65, L9 35/65 |
| FlappyBird | L2 15%, L3 20%, L5 25%, L7 40% | L5 | L7 100% |
| Pong | L1 15%, L2 25%, L3 60% | L2 | L3 100% |
| SuperMario | L1 15%, L4 20%, L8 30%, L9 35% | L3, L4 | L8 30/65, L9 35/65 |
| Tempest Run | L1 15%, L3 20%, L4 30%, L5 35% | L3 | L4 30/65, L5 35/65 |

## Scoring

Harbor retains the verifier's native `primary_score` for each scored episode.
RaceGame awards 100 for reaching the trophy and 0 otherwise. FlappyBird awards
0.5 per pipe half, equivalent to one point per pair. Pong counts returns from
both paddles. SuperMario uses the native dashboard points. Tempest Run rounds
native distance down to a multiple of ten. Native death and frame limits apply.

The ranked report uses the frozen weights and anchors in
[`configs/vmage-practice.toml`](../../../configs/vmage-practice.toml).

- RaceGame's level score is `raw / 100`. The reference win count is descriptive,
  including 0/10 on L8 and L9. A trophy still earns the full level weight.
- For the other games, level score is `min(1, max(0, 0.30 * raw / anchor))`.
  The anchor is the arithmetic mean of ten valid, independent Standard
  episodes with Codex 0.167.1 and DeepSeek Flash at high reasoning effort,
  seed 0 and a 600-second deadline. Verifier-approved zeroes enter the mean.
  Infrastructure failures are excluded from the calibration sample. The same
  anchor applies to both modes. A raw score at the anchor earns 0.30. Native
  limits can keep a level's maximum below 1, as on SuperMario L1, L8 and L9.
- Within a game, take the weighted mean over the levels in that mode. The
  formal weights are the Standard weights restricted to the formal set and
  divided by their sum. The mode score averages all five games equally.
- A complete two-mode run reports `0.70 * standard + 0.30 * practice_to_test`.
  It also reports Standard on the same eight formal levels and the difference
  between those matched mode scores. A single-mode run reports its mode score.
  An invalid or missing result prevents publication of a score for that mode.

The native `success` field is diagnostic. It represents the trophy in RaceGame
and a positive native score in the other games. Ranked scoring uses the verified
native score.

## Running

| Harbor suite | Coverage |
| --- | --- |
| `vmage-ranked` | 19 Standard levels used for ranking |
| `vmage` | 33 levels in the upstream default selection |
| `vmage-extra` | Tempest Run L5 |
| `vmage-smoke` | One L1 task per game for integration checks |

Inspect the ranked tasks with `harbor run --game-suite vmage-ranked --standard --list`.
For the two-mode evaluation, supply a Harbor JSON profile with one vision-capable
agent and its provider credentials configured as described in the main README.

```bash
python scripts/vmage_practice.py --mode both \
  --profile /path/to/agent-profile.json --output /path/to/new-run
```

Use `--mode standard` or `--mode practice` to run one mode. For Codex profiles
with externally supplied vision capability metadata, pass `--catalog` with the
model catalog JSON. The output directory must be new and bind-mountable by
Docker. The runner keeps the Harbor jobs, a copy of the scoring configuration,
and `results.json` containing verified raw scores, practice records, and ranked
scores. Model credentials are provided through the configured Harbor agent.

## Native behavior, isolation, and packaging

The public image is the native screenshot scaled to height 360. FlappyBird uses
202×360 and the other games use 480×360. Each decision advances three native
frames, except SuperMario's five. Tempest Run applies the chosen action in the
first frame and NONE in passive frames. The other games repeat the chosen
action. Invalid actions leave the state and frame ledger intact. RaceGame and
SuperMario apply their frozen native capture-ledger limits. Native configuration,
parsed objects, audit state, and reference actions remain in trusted containers.

The simulator seals the native evidence and the independent verifier grades it.
Scored tasks retain audit video at the decision cadence. Practice records keep
episode scores and end reasons. Practice does not encode transient replays.

Builds fetch and verify upstream commit
`95d5d4a445bb0b75cce765c93107d87f84613e4d` and archive SHA256
`1047daa50004003eb9848205e1c420679e51d54d9a38acd3155da4aa8680e919`. The selected
payload and dependencies are frozen under
[`benchmarks/vmage/common`](../../benchmarks/vmage/common/). Native source and
assets are fetched at build time. Redistribution permission is unresolved.
Use the resulting evaluation images for internal research.
