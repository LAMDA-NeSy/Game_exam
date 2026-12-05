# CodinGame · Ocean of Code

**Task.** Find and defeat the opposing submarine while keeping your own submarine afloat.

## Rules

- Navigate through water cells, track which cells you have already visited since surfacing, and charge systems as you move. The opposing submarine's position is hidden. You receive the actions the referee makes public and can use them to constrain the opponent's possible location.
{{condition}}

## Scoring

The referee ranks submarines by the native outcome. A win, draw or loss earns 1, 0.5 or 0 in each match. Average both seat orders on each scheduled map, then average the maps.

{{client}}

### Observations

Read `width height myId` and then the map rows. Islands are `x` and water is `.`. Print your starting water coordinate as `x y`. On later turns read `x y myLife opponentLife torpedoCooldown sonarCooldown silenceCooldown mineCooldown`, followed by the sonar result (`Y`, `N` or `NA`) and the opponent's public orders for the previous turn. A power is ready when its cooldown is zero. A public `MOVE` gives the direction, `SURFACE` gives the sector, and `SILENCE` omits its direction and distance.

### Actions and feedback

Use `MOVE direction system` to move one cell and charge `TORPEDO`, `SONAR`, `SILENCE` or `MINE`. Omit the system to move without charging. Other commands are `SURFACE`, `TORPEDO x y`, `SONAR sector`, `SILENCE direction distance`, `MINE direction`, and `TRIGGER x y`. Use `N`, `E`, `S` or `W` for directions. Separate commands with `|` to execute them left to right. Use each command type at most once on a line.

Your initial cell and each cell crossed by your own `MOVE` or `SILENCE` are part of your trail. Every step must enter an unvisited water cell. `SILENCE` moves zero to four steps in one direction. Use `SURFACE` to clear your trail at the cost of one life. Your current cell remains visited. The opponent surfacing affects only its own trail.

A torpedo target must be reachable in at most four orthogonal steps through water from your position when the command executes. The trail does not block the torpedo's path. A shot that lacks charge or range is skipped. If the referee finds no valid command, it surfaces your submarine. `SONAR sector` accepts integers from 1 to 9. The sectors are 5×5 groups numbered across the 15×15 map from the top left. `MINE direction` puts a mine in an adjacent water cell. `TRIGGER x y` detonates one of your mines, starting on the next turn after placement.

The first reply has 1,000 ms and later replies have 50 ms.
