# LSY Drone Racing

The [agent instructions](lsy-drone-racing-level2-i01-standard/instruction.md) describe one standard task with a development phase followed by blind program evaluation. The game uses the [upstream simulator](https://github.com/learnsyslab/lsy_drone_racing/tree/13b69b176f52bf1c92f2830c6d4c133fe69c2797) under MIT. The upstream commit, original and packaged configuration digests and license live in [the benchmark directory](../../benchmarks/lsy_drone_racing/). Only the single-player simulation is registered. There is no hardware integration.

Suite 1.0.1 clarifies collision and control rules and adds a runnable practice example. The simulator and scoring are unchanged. Keep results from 1.0.0 separate because the instructions and task digest changed.

## Run a reference or negative control

Use an editable Game Exam checkout with Harbor 0.23.0, Linux amd64, Docker Compose and a containerd image store that can resolve local files-only images by digest. Base and monitor images and build dependencies need to be available at build time. The new files-only image can be assembled from the checkout. The CI checks validate its content without a registry push.

```bash
python scripts/prepare_games.py --suite lsy-drone-racing --validate-only
harbor run --game-suite lsy-drone-racing --standard --list
```

Generate a 32-byte random panel key once per competition in a private directory outside the checkout and jobs. Keep it for every entry and retry on that panel. The following example creates a fresh smoke panel. Choose a new output directory for each invocation.

```bash
umask 077
work=$(mktemp -d)
openssl rand -hex 32 > "$work/panel.key"
export LSY_PANEL_KEY="$(cat "$work/panel.key")"
python scripts/prepare_games.py --suite lsy-drone-racing --output "$work/lsy.json"
for agent in oracle nop
do
  harbor run -c "$work/lsy.json" -c "configs/harbor/$agent.json" \
    --jobs-dir "$work/jobs" --job-name "lsy-$agent" \
    --plugin game_harbor:GameRecords -y
done
python scripts/lsy_leaderboard.py "$work/jobs/lsy-oracle" "$work/jobs/lsy-nop"
unset LSY_PANEL_KEY
```

Set the same secret on the host when launching a suite containing this task, including `--all`. It is passed through the verifier environment only. Missing or invalid keys invalidate evaluation. A new panel may yield a different reference score. A missing entry produces 20 `no_entry` records and no mean. Preserve the job directories, staged task, runtime image metadata and panel key separately for reproducibility.

For a model trial, use the complete `configs/harbor/codex-deepseek.json` profile with the prepared task and a fresh job name. Supply credentials using the native agent configuration and ensure the school network can reach the provider from Harbor. Codex 0.167.1 is preinstalled for that profile. Other CLI versions or agents may require a rebuilt image. Runtime package downloads are closed. Only api.openai.com, api.deepseek.com and api.anthropic.com are allowlisted during development. The profile disables search, apps and plugins. Host filtering cannot inspect requests inside HTTPS. For scored trials use an account with provider-side retrieval and hosted tools disabled and audit the agent logs. Do not pass a general proxy or the panel key to the agent.

## Runtime and scoring

- The harness grants 1,800 seconds for development. The public service accepts repeatable Level 0 resets, edited layouts and optional perturbations. An agent may also run independent simulations. The nominal track is public. The observation returned by the simulator masks unseen object poses. Each action advances ten 500 Hz physics steps. Headless CPU execution keeps the native reward, collisions, termination and 1,500-action Gymnasium limit.
- Only the simulation and environment sections of the level files are packaged. Rendering is disabled in the adapter. The instance's `initial_state_sha256` identifies the packaged public Level 0 configuration. The restartable development service has no single frozen first observation. Seed 1337 is public and used for checks.
- Collection freezes regular files in `/app/output/submission/`. The worker imports one class in `controller.py` with the public controller base. Each of the 20 private Level 2 races starts a new unprivileged process in a read-only filesystem with a syscall allowlist. Only the verifier owns the simulator. The worker receives public observations and nominal configuration through bounded JSON messages. No network is available during verification.
- The verifier derives a fixed ordered seed panel from the private key, checks for duplicate seeds, and stores only its digest in the event. The program limits are documented in the instructions. A failed controller call fails the race. A broken sandbox or instance mismatch invalidates the run.
- Inspect `<job>/<trial>/verifier/event.json` for submission file hashes, practice counts and 20 race records. `metrics.json` and the GameRecords summary report completion rate. At least ten finishes qualify. The ranking script recomputes the score from trusted events, checks trial validity, primary score, reward consistency and archived submission hashes, and refuses comparisons across different task, instance or panel digests. Qualified entries are ranked by exact total successful ticks divided by 50 times the finish count. Equal fractions tie. Finishing on action N contributes N − 1 ticks. Native reward is diagnostic only.

## Regression checks

```bash
python ci_checks/check-games.py
python game_first_exam/tests/test_game_harbor.py
docker build -f game_first_exam/tests/envs/lsy_drone_racing.Dockerfile -t game-tests:lsy_drone_racing .
docker run --rm --network none -v "$PWD:/repo:ro" game-tests:lsy_drone_racing bash game_first_exam/tests/run.sh lsy_drone_racing
```

Use the repository common test image for the common tests. Keep secrets, model logs, generated images and trial outputs outside Git. A successful oracle run tests integration and gives no information about which model will perform best.
