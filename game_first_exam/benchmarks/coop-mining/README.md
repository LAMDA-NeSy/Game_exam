# Melting Pot 2.0 · Coop Mining

Game Exam freezes four single-focal scenarios with five native background
miners. The model controls the evaluated miner through the
standard Python game client. All six players advance on each submitted action.
The public view contains the native 88×88 egocentric RGB image, beam readiness,
and score feedback. The recorder uses the native 216×216 spectator view.

| Task family | Native scenario | Seed | Background behavior | Reference target |
| --- | --- | ---: | --- | ---: |
| `cooperators` | `coop_mining_0` | 7 | Five gold-seeking partners | 348 |
| `mixed-residents` | `coop_mining_1` | 3 | Five miners alternate between iron and gold | 232 |
| `partner-choice` | `coop_mining_5` | 3 | Four iron-seekers and a sampled partner that mines gold | 433 |
| `iron-competition` | `coop_mining_2` | 3 | Five iron-seekers competing for the same deposits | 35 |

The simulator pins upstream commit `700f646626c46b34292ae72b7007305afc85e8c0`, its
Lab2D wheel and the v2.0.0 `coop_mining/puppet_0` asset. The upstream source is
licensed under Apache 2.0. Its reward gives one point for iron and eight points
to each of the two miners who extract a gold deposit together. Native endings
are preserved. Game Exam applies a common 1,000-action cap and a 3,600-second
wall-clock backstop. Reading observations and planning leave native time paused.

The primary metric is `min(1, native_return / target)`. Each target is an
attained total from an independently generated frozen reference action trace.
The first three references use upstream mining policies. The iron-competition
reference uses a local planner with the full board and positions for verification.
The verifier checks the focal score against native ore extraction counts and
the bound instance. Game Exam aggregates each family separately.

```bash
harbor run --game-suite coop-mining --standard --list
harbor run --game-suite coop-mining --standard -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords --plugin game_spectator:GameSpectator
harbor run --game-suite coop-mining --standard -c configs/harbor/codex-deepseek-high.json \
  --plugin game_harbor:GameRecords --plugin game_spectator:GameSpectator
```

The task allowlists start empty. The calibration profile supplies the selected
model API host and disables web search and external connectors. The spectator
plugin writes `live/<trial>.png`, and Harbor collects the native MP4 and final
frame.

At intake, Codex 0.167.1 with `deepseek-flash` at high reasoning effort scored
32.04% on cooperators (2 trials), 29.79% on partner choice (4), 16.59% on
mixed residents (2) and 12.86% on iron competition (4). These are mean
target fractions across equivalent frozen instances, including earlier
suite versions where the task configuration and reference replay are
identical. Eleven trials reached 1,000 actions and one stopped at 998.
