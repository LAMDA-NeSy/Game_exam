# FightingICE Arena

FightingICE Arena gives each native Harbor coding agent a 30-minute session
to develop one GARNET controller. The agent can repeatedly test revisions
against three fixed coaches. A separate tournament runs the sealed submissions
in the stock DareFightingICE 7.1 engine.

## Train and seal

From the repository root with Harbor 0.23.0 and Docker installed, download
the release and resource ZIPs from the
[official 7.1 release](https://github.com/TeamFightingICE/FightingICE/releases/tag/v7.1).
Use one [native agent profile](../../../configs/harbor/) per session.
Set `extra_allowed_hosts` in that profile to the exact hostnames of the
selected model API. The task's Harbor allowlist starts empty. For the
DeepSeek Codex profile the only model API hostname is `api.deepseek.com`.
The task image installs the pinned Codex CLI during image build, before the
restricted authoring session starts.

```bash
FTG=game_first_exam/benchmarks/fightingice
python "$FTG/arena.py" train \
  --model /path/to/profile-a.json \
  --release /path/to/DareFightingICE-7.1.zip \
  --resources /path/to/resource-7.1.zip \
  --output /path/to/runs/arena-a
```

Use a new output directory outside the checkout for each participant.
The [repository task prompt](arena_task/instruction.md) is saved in each run as
`task/instruction.md`. The clock starts with Harbor's agent phase and ends
after 1,800 seconds or when the agent exits. `--seconds` updates both the
budget and the generated prompt. Compare participants trained with the same
budget and runtime.
Arena uses this standalone entry point to generate Harbor training tasks
and schedule tournaments from the sealed submissions.

Inside the task, `arena_client.py spar LEVEL` takes a snapshot of the current
`/app/output/` code and runs a single GARNET round with the selected coach.
Level 1 advances and attacks at close range. Level 2 adds distance-sensitive
actions and guarding. Level 3 uses the native `MctsAi23i`. The client prints
the round result or a diagnostic. `arena_client.py submit ID` selects the
specific passing practice snapshot. Training seals the last accepted submission
as `submission/` and records its hashes and agent provenance in `submission.json`.
Use `practice/` to inspect the feedback and original native logs for each run.
Harbor's own records remain under `harbor/`.

## Run the tournament

```bash
python "$FTG/arena.py" plan --output /path/to/runs/event \
  model-a=/path/to/runs/arena-a model-b=/path/to/runs/arena-b
python "$FTG/arena.py" run /path/to/runs/event \
  --release /path/to/DareFightingICE-7.1.zip \
  --resources /path/to/resource-7.1.zip
python "$FTG/arena.py" summarize /path/to/runs/event
```

Each pair plays two three-round matches with sides reversed. At the end of
each round, higher remaining HP wins the round. More round wins take the
match. A match win is three points, a draw one point and a loss zero points.
Ties in total points are broken by net round wins, then by total remaining-HP
difference. Exact ties share a rank. A single controller forfeit gives the
opposing controller a match win. A double forfeit awards zero points to both.
Forfeits add zero to the round and HP tiebreakers.

The plan copies the sealed submissions, hashes and schedule into the event
directory. Each match runs in fresh containers with no network and read-only
controller code. Both phases use the same delayed structured frame interface
and real-time engine. Infrastructure failures stop the run and retain the
attempt logs. Rerun the `run` command to continue the frozen schedule from its
last verified match. `leaderboard.json` is derived from completed matches and
can be recalculated with `summarize`.
Use `--workers N` for concurrent matches on a host with enough CPU capacity
for one engine and two controllers per match. Keep the setting consistent
across runs that you plan to compare.

## Export match videos

The exporter rechecks the completed tournament from native evidence. It
matches each `.dat` recording against the character, frames and remaining
HP in the report, then records the original 7.1 graphical playback in an
offline container. It checks the rendered round lengths and writes a silent
960×640 H.264 MP4, poster and `replays.json`.

```bash
docker build -f "$FTG/arena.Dockerfile" -t game-exam:fightingice-arena "$FTG"
docker build -f "$FTG/replay.Dockerfile" -t game-exam:fightingice-replay "$FTG"
python "$FTG/replay.py" /path/to/runs/event \
  --release /path/to/DareFightingICE-7.1.zip \
  --resources /path/to/resource-7.1.zip \
  --output /path/to/runs/event-videos \
  --match 1
```

Repeat `--match` to select multiple matches, or omit it to export the whole
event. Render failures are recorded per match in the manifest.

## Validation

- A Harbor Oracle session tested and submitted two revisions against native
  `MctsAi23i`, once per side. A separate timeout test checked that the last
  accepted revision was sealed even with newer edits in the workspace.
- The coaches played one round per side against each of the other two
  coaches. Level 3 won its four rounds, Level 2 won both rounds against
  Level 1, and Level 1 lost its four rounds.
- Three frozen validation controllers played all six tournament matches.
  The leaderboard was recomputed from native evidence. A separate native test
  verified that an import failure was attributed to the correct controller.
