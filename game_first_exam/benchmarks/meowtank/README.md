# Meow Tank code submission series

Two native Harbor coding agents practice independently and each submit one C++20 source file. A trusted host coordinator collects the two sealed sources, recompiles against the unchanged upstream SDK, and plays 30 games on 15 official maps. Each map is played with swapped seats. The separate schedule is four open, four brick, four water, and three steel maps.

The `baseline` Compose service holds the practice opponent outside the development image. The agent's candidate runs in the development container. The practice service accepts a seed, style, seat and one order per turn. It returns public board states and a replay, with the baseline's debug output and CPU measurements omitted. It mounts no task files and publishes no host port. The practice service, CLI and shipped map generator enforce `0 <= seed < 2^32`. Official seeds come from `[2^62, 2^63)` and the coordinator rejects out-of-range or duplicate official seeds. It commits a salted schedule before development, keeps the actual schedule in a private host directory and reveals it with the formal result. Practice and formal containers do not mount that directory. Since agents can write local simulation code, the access boundary is the private, high-entropy schedule, combined with the practice seed restriction. A local program can always implement another map generator. Do not reuse or disclose a formal schedule before the two submissions are sealed.

The vendored source lives under `task/environment/vendor/`. It is from [meow-ai-arena Tank, 90d26ce](https://github.com/chen-006/meow-ai-arena/tree/90d26ce8e710f27e0d7b200172630c8a41722c7b/tank/workspace). The original MIT notice is included. `restrict_practice.py` changes only the copy installed in the development image. The formal compiler mounts the unmodified upstream header and main from the checkout. Formal match outcomes use native game rules, the native protocol and native penalties. Per-bot Docker sandboxes use a host-verified cgroup v2 CPU counter. This requires a local Linux Docker endpoint with host-visible container PIDs. The attachment process time is not used.

This paired code-submission workflow uses the native Harbor local-task entry. Its development tasks are staged by the series coordinator. The 30-game head-to-head result belongs to the pair of submissions, so this workflow does not register a single-agent Game Exam suite score. One Harbor job contains one unprivileged development trial and one root collection hook. The hook freezes development processes by UID, safely reads a regular file with a 1 MiB limit and exports a root-owned sealed manifest; the host checks the submitted bytes against it. The official result is a two-participant artifact, independent of Harbor's single-agent reward. The underlying `result.json` and other Harbor records are preserved.

## Running on a trusted Linux host

Use Python 3.12+, Harbor 0.23.0, Docker with Compose v2, cgroup v2, and a host C++20 compiler for the trusted native referee. The commands run from the repository root. If your build needs a proxy, export the approved proxy variables before building. The pinned Python base, the development image and the baseline service image must be available to the Docker controller.

```bash
tank=game_first_exam/benchmarks/meowtank
run="$PWD/output/meowtank-example"
mkdir -p "$(dirname "$run")"
docker build --network host --build-arg http_proxy --build-arg https_proxy \
  --target baseline -t gameexam-meowtank:baseline "$tank/task/environment"
docker build --network host --build-arg http_proxy --build-arg https_proxy \
  --target development -t gameexam-meowtank:development "$tank/task/environment"

python "$tank/series.py" prepare "$run"
python "$tank/series.py" develop "$run" \
  --a configs/harbor/oracle.json --b configs/harbor/oracle.json
python "$tank/series.py" official "$run"
```

The prepare command prints the schedule commitment. The oracle profiles submit the shipped starter without model credentials. Oracle development and practice use an internal Compose network. Real development and practice share the job's Harbor egress network namespace, with separate filesystems and processes. The coordinator records the development, baseline and runtime image IDs in the run directory. Keep these local image tags stable for the duration of the run. For a real development session, use one native Harbor agent profile per slot and pass each approved hostname via `--host` (repeatable). The Harbor Docker controller must be able to enforce that allowlist, including its pinned Alpine kernel probe and proxy image. The coordinator rejects unspecified real-agent allowlists. `--parallel` is available when enough equivalent cores are available. Formal play is serial. `official --cpus SEAT0 SEAT1` can pin comparable host cores to seats. Repeat runs use a new output directory, seeds and commitment.

Each participant receives 1,800 seconds to develop. The formal budget is 2,000 CPU ms for startup and turn one, 50 CPU ms thereafter, with native 4 s / 2 s wall safeguards. An invalid or missing submission or a compilation failure forfeits the series. An infrastructure failure in a game retries the same schedule entry once, recording the earlier attempt. The report names a winner only on a fully graded 30-game series or a one-sided submission forfeit. A completed series can also draw.

The data directory contains the two Harbor jobs and the trusted `official/match.json`, `games.csv`, `games/*.json`, source and binary hashes, native replays and the revealed schedule. Files are internal research artifacts, scoped to the current run. Source code, profile secrets and unsealed schedules should stay private. The public Docker build context contains only the fixed exercise, with no private maps.

Run focused checks with `python "$tank/test_meowtank.py"`. Verify shipped source with `(cd "$tank/task/environment" && sha256sum -c UPSTREAM.sha256)`. The general Game Exam suite checks continue to run through `ci_checks/check-games.py`.
