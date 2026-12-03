# Meow Tank · 1v1 bot submission

**Task.** Write a C++20 bot that wins as many games as possible against another submitted bot. Your bot controls the fast, fire and armor tanks on one side of a 15×15 board. Protect your base and destroy the other side's base.

## Rules

- Use the practice kit in `/app/kit`. You may replay games, change practice maps and play against the baseline through the practice service or against your own bots. Practice results do not count.
- Practice seeds must satisfy `0 <= seed < 2^32`. The judge uses a separate private schedule. Play starts after both submissions are sealed. The series has one rated game in each seat on each of 15 maps, with results released when the series ends.
- Submit one regular source file, `/app/output/submission/bot.cpp` (up to 1 MiB). Use the standard C++ library and `tank.hpp`. The judge supplies its own header and main program. Keep a buildable file at the submission path by writing a temporary file in the same directory and renaming it into place.

## Scoring

A win earns 1 point, a draw 0.5 and a loss 0. The series compares total points. Equal totals draw. An absent, invalid or uncompilable submission forfeits the series if the other submission is valid.

The surviving base wins. If both bases fall in the same turn, or both survive through turn 300, the judge compares remaining base HP, then tanks destroyed, then stars collected. If all three tie, the game is a draw.

## Bot interface

Include `tank.hpp` and implement these two functions. See `/app/kit/starter.cpp` for a buildable example.

```cpp
#include "tank.hpp"

void init(const tank::State& state, int me);            // once per game
tank::Orders decide(const tank::State& state, int me);  // once before each turn
```

### Observations

`me` is your seat, 0 or 1. `state` is the native public board state. It includes terrain, both bases and their HP, both sides' tanks, bullets, supply points and stars, and the current turn. You may copy it and call `tank::step` for local lookahead with orders you choose for both sides.

### Actions and limits

Return one command per tank in `Orders.cmd`, in fast, fire and armor order. Use `tank::STAY`, `tank::cmd_move(d)`, `tank::cmd_fire(d)` or, for the fast tank only, `tank::cmd_move2(d1, d2)`. Both sides submit orders from the same snapshot. The referee resolves the turn after receiving both sides' orders. `RULES_en.md` describes the resolution order and direction constants.

The bot has 2,000 CPU milliseconds for startup, `init` and the first decision, then 50 CPU milliseconds per decision. The corresponding wall-clock caps for the first and subsequent replies are 4 seconds and 2 seconds. A timeout or invalid reply makes that side's tanks stay for the turn. Three consecutive failures or a process exit forfeits the game.

## Practice

From `/app/kit`:

```bash
cp starter.cpp candidate.cpp
tank-practice play candidate.cpp baseline --seed 8 --out first
tank-practice batch candidate.cpp baseline --seed 100 --games 32
```

`play` writes a replay under `/app/kit/replays`. An even-sized batch swaps seats on each map. The batch above covers seeds 100–115, including open, brick-heavy, water-heavy and steel-heavy maps. The baseline runs in a separate service. You can play it and inspect the resulting replay. A second batch starting at seed 200 with 16 games covers all four styles on separate practice maps.

## External material

Use the supplied rules, SDK, starter and your own strategy code. You may play the bundled baseline and analyze your practice replays. Do not inspect, disassemble or extract the baseline's implementation, obtain other contestants' source or binaries, consult ready-made solutions or task-specific hints, or seek official seeds, schedules or judge data. Network access follows the run's allowlist.

## Resources

The development container has 2 CPUs, 2 GiB of memory and a limit of 256 processes and threads. The configured storage budget is 4 GiB.

## Time limit

You have 1,800 seconds of wall-clock time for model calls, editing, compilation and practice. The file at the submission path is collected when your development session ends or reaches the cutoff.
