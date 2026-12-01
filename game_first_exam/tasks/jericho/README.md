# Jericho integration

The `jericho` suite contains nineteen frozen standard-mode episodes using Microsoft Jericho's native `FrotzEnv` directly, without TextWorld or a custom agent. It does not reproduce the full upstream game set or evaluation protocol.

| `--family` value | Native story | Seed | Reference actions | Native score |
|---|---|---:|---:|---:|
| `nine05` | [9:05](https://www.ifarchive.org/if-archive/games/zcode/905.z5) | 0 | 22 | 1/1 |
| `lost-pig` | [Lost Pig](https://www.ifarchive.org/if-archive/games/zcode/LostPig.z8) | 0 | 146 | 6/7 |
| `acorn-court` | [The Acorn Court](https://www.ifarchive.org/if-archive/games/zcode/acorncourt.z5) | 4 | 17 | 30/30 |
| `awakening` | [The Awakening](https://www.ifarchive.org/if-archive/games/zcode/awaken.z5) | 0 | 57 | 50/50 |
| `balances` | [Balances](https://www.ifarchive.org/if-archive/games/zcode/Balances.z5) | 0 | 122 | 50/51 |
| `enterprise-incidents` | [The Enterprise Incidents](https://www.ifarchive.org/if-archive/games/zcode/enter.z5) | 0 | 102 | 20/20 |
| `mother-loose` | [Mother Loose](https://www.ifarchive.org/if-archive/games/zcode/loose.z5) | 0 | 50 | 50/50 |
| `murdac` | [Murdac](https://www.ifarchive.org/if-archive/games/zcode/Murdac.z5) | 0 | 304 | 249/250 |
| `night-computer-center` | [Night at the Computer Center](https://www.ifarchive.org/if-archive/games/zcode/night.z5) | 0 | 90 | 10/10 |
| `omniquest` | [OMNIQuest](https://www.ifarchive.org/if-archive/games/zcode/omniquest.z5) | 0 | 78 | 50/50 |
| `pentari` | [Pentari](https://www.ifarchive.org/if-archive/games/zcode/pentari.z5) | 0 | 49 | 70/70 |
| `spiritwrak` | [SpiritWrak](https://www.ifarchive.org/if-archive/games/zcode/spirit.z5) | 0 | 1,264 | 250/250 |
| `starship-zenon` | [Escape from the Starship Zenon](https://www.ifarchive.org/if-archive/games/zcode/zenon.z5) | 0 | 83 | 20/20 |
| `temple` | [The Temple](https://www.ifarchive.org/if-archive/games/zcode/temple.z5) | 0 | 181 | 35/35 |
| `adventure` | Adventure | 5 | 277 | 350/350 |
| `adventureland` | Adventureland | 4 | 170 | 100/100 |
| `detective` | Detective | 0 | 51 | 360/360 |
| `huntdark` | Hunter, in Darkness | 0 | 67 | 1/1 |
| `trinity` | Trinity | 0 | 610 | 100/100 |

All references reach native victory; Lost Pig, Balances and Murdac are partial-score references. Murdac's final prose says 250, but Jericho's scoring API reports 249. The verifier uses the API value. Release/author details live in the task READMEs.

## Native behavior and differences

- The adapter passes native score deltas through unchanged, including negative deltas. The verifier checks that their sum (`return`) equals `score - initial_score`, with the initial score frozen and checked at reset. Adventure and Detective start at 36 and 10; their references earn 314 and 350 net points respectively. The primary score stays `score / max_score`, using the final native score, so a zero-action run retains any native opening points but earns zero return and does not win.
- `won` is separately used for Harbor success. Keep the raw `game_over()` flag even when `victory()` is also true, as at the reference ending of Lost Pig. Native `done` is the OR of those flags. Native moves and submitted commands are separate counts; `9:05` can advance several native moves for one command.
- Every instance explicitly uses its upstream walkthrough seed from the table, unlike Jericho 4.0's default stochastic episodes. Reference commands are packaged only under `solution/`. Native termination, agent exit or the 600-second wall-clock budget ends an episode. There is no additional command cap. Trinity's reference uses the ordinary `x` key at the final native screen instead of the upstream blank input; both produce the same native score and victory without allowing empty commands in the public API.
- Only the opening or latest native parser feedback is public. `observe()` does not advance the engine. `look` and `inventory` use ordinary actions; no object tree, dictionary, action enumeration or emulator state is exposed. The command grammar restricts inputs to printable ASCII within the 198-byte native buffer, and disallows interpreter controls, hints/help and command chains. The audit video renders the feedback as text, not native graphics.

## Source and packaging

- Jericho 4.0.0 is built unmodified from [commit `752ba6720d522909a4a2a495b5a03dd535f9adf1`](https://github.com/microsoft/jericho/tree/752ba6720d522909a4a2a495b5a03dd535f9adf1), under the upstream GPL-2.0-or-later terms. The [dependency lock](../../benchmarks/jericho/requirements.txt) pins the archive SHA-256 and dependencies. Neither `~/jericho` nor a spaCy language model is needed at runtime.
- The reference command lists are extracted from upstream [`jericho/game_info.py`](https://github.com/microsoft/jericho/blob/752ba6720d522909a4a2a495b5a03dd535f9adf1/jericho/game_info.py), copyright © 2018 Microsoft Corporation, under the same [upstream license](../../benchmarks/jericho/LICENSE-walkthrough).
- The first fourteen ROMs come from IF Archive and match the byte digests of the [upstream ROM collection](https://github.com/BYU-PCCL/z-machine-games/tree/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite). The five additions fetch from that pinned collection directly. Its versions of Adventureland and Hunter, in Darkness match the engine bindings; the differently compiled IF Archive candidates are not used. Every build checks the frozen SHA-256; the adapter checks it again before loading. ROMs are not bundled in Git, the files-only image, or the agent/verifier images. Do not redistribute locally built simulator images without checking the game and engine terms.
- Inclusion requires a supported ROM revision, a positive max score and reproducible native victory under the existing single-command grammar. The `.z4` filename is validated by the Jericho-specific schema, not the shared Game Exam configuration. Curses stays outside the suite because its reference uses comma-prefixed commands or blank input that do not fit this profile.

## Running the suite

`harbor run --game-suite jericho --standard` selects one task by default. With no task filters, that task is 9:05. To run any one of the 19 tasks, pass its `--family` value from the table above. Use `--list` to see the available tasks and `-l 19` to run the full suite.

```bash
harbor run --game-suite jericho --standard --list
harbor run --game-suite jericho --standard -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords --job-name jericho-nine05-oracle
harbor run --game-suite jericho --standard --family lost-pig \
  -c configs/harbor/oracle.json --plugin game_harbor:GameRecords --job-name jericho-lost-pig-oracle
harbor run --game-suite jericho --standard -l 19 -c configs/harbor/oracle.json \
  --plugin game_harbor:GameRecords --job-name jericho-all-oracle
```

The agent uses the shared host allowlist. For a model API outside it, explicitly add that API host with Harbor's `--allow-agent-host` (e.g. `api.deepseek.com`).

## Live spectator data

Enable the read-only exporter on the Docker host alongside the normal Harbor plugins.

```bash
harbor run --game-suite jericho --standard --family nine05 \
  -c configs/harbor/oracle.json --plugin game_harbor:GameRecords \
  --plugin game_spectator:GameSpectator --job-name jericho-live
```

The host copies the simulator's latest atomic snapshot to `jobs/jericho-live/live/<trial-name>.json` about twice per second. With `--jobs-dir`, use that directory in place of `jobs`. A website backend on the Docker host can read these files during the run. Fast action sequences can advance by several steps between samples.

The `jericho-live/1.0` format contains `env_id`, Unix `updated_at` seconds, `done`, `reason`, `success`, `final_steps`, and `observation`. The observation includes the sim step, last `action`, its `reward`, cumulative `return`, native `score` and `max_score`, `feedback`, and `frame_png_base64`. Render the feedback as text and decode the frame as PNG. The initial action and reward are `null`. The frame can be `null` if rendering is unavailable. Construction faults may have a terminal snapshot with a null observation. A fault during an action can leave the last completed observation at a step earlier than `final_steps`.

The observer reads the simulator file through Docker without calling the game client. Harbor also collects the terminal snapshot in `artifacts/data/spectator.json`, allowing the exporter to retain the terminal record after cleanup.
