# CodinGame · Mean Max

**Task.** Collect more water than two rivals. Control three vehicles and account for inertia, collisions and their distinct roles.

## Rules

- The Reaper gathers water from wrecks. A Destroyer can ram a tanker to create a wreck. The Doof generates rage that your team spends on skills. All three teams' commands resolve in the same round.
{{condition}}

## Scoring

Native water scores determine the ranking. Each comparison with an opponent earns 1, 0.5 or 0 for a higher, equal or lower score. Average the two opponent comparisons and all six seat orders.

{{client}}

### Observations

Read six lines, your score followed by the two opponent scores, then your rage followed by the two opponent rage values. Read the unit count and that many lines of `id type player mass radius x y vx vy extra extra2`. Player 0 is your team in your input, 1 and 2 are the other teams, and -1 is neutral. Types 0, 1 and 2 are the three vehicles in output order. Types 3 and 4 are tankers and wrecks. The remaining types are active effects. A wreck's extra field holds its remaining water.

### Actions and feedback

Print three lines in Reaper, Destroyer and Doof order. Each line is `x y power` (thrust from 0 to 300), `SKILL x y`, or `WAIT`. Skills use shared rage and must target within range. The first response has 1,000 ms and subsequent responses have 50 ms.
