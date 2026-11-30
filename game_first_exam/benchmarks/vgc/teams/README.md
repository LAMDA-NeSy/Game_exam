# VGC exam team pool

The 64 "unseen" evaluation teams, frozen from VGC-Bench (`cameronangliss/vgc-bench`).

## Selection (matches VGC-Bench generalization test)

- Regulation: `reg_ma` (`gen9championsvgc2026regma`), 752 team files total.
- `random.Random(run_id).shuffle(range(752))` with `run_id = 1`, then take the **last 64** (`take_from_end=True`), exactly as `vgc_bench/src/teams.py RandomTeamBuilder._select_paths` does for the generalization test.
- Format: multi-line Showdown/pokepaste team text (6 Pokémon blocks), parsed by poke-env's `Teambuilder.parse_showdown_team`.

## Pairing

Both sides of a battle draw independently from this pool (mirror matches allowed), matching VGC-Bench's `RandomTeamBuilder.yield_team` (`random.choice`). The smoke instance uses `PC363` (team1) vs `PC253` (team2).

## Source

- `teams/reg_ma/*.txt` of `https://github.com/cameronangliss/vgc-bench` (commit `d79f9532947ac114dce1dda2456a590afcd375b2`).
