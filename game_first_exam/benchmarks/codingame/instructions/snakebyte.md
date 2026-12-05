# CodinGame · SnakeByte

**Task.** Control your team of snakebots on a platform grid. Collect power sources, avoid collisions and keep body parts on the board as gravity acts.

## Rules

{{condition}}

## Scoring

Your team competes against one opponent. The referee ranks final total surviving body length, with a losses tiebreak. Each scheduled game is worth 1 for a win, 0.5 for a tie and 0 for a loss. Both seat orders count equally.

{{client}}

### Observations

Read your player index, width and height on separate lines, then height map strings (# is a wall). Read the snake count per player, then that many friendly IDs followed by that many opposing IDs, one per line. Every turn read the power-source count and its x y lines, then the live snake count. Each snake line contains its ID and a head-first body encoded as x,y:x,y:... . Coordinates increase right and down.

### Actions and feedback

Print one line, e.g. `12 UP;15 LEFT` using your live IDs, or `WAIT`. Available directions are UP, DOWN, LEFT and RIGHT. A snake continues in its current direction by default. Reversing is illegal. Movement is simultaneous, followed by collision resolution and falling. The first response has 1000 ms, subsequent responses 50 ms.
