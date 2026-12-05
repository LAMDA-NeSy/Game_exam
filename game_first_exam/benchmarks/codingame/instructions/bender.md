# CodinGame · Bender – Episode 4

**Task.** Write a solver that reads a maze and produces a short movement program to bring Bender to Fry.

## Rules

{{condition}}

## Scoring

An unsuccessful native result earns zero. For a successful result the reward is the map's fixed reference length divided by the length of your output line, capped at 1. All characters including function definitions and separators count. The exam averages the scheduled map scores.

{{client}}

### Observations

Read width and height, then height grid lines (. empty, # wall, + movable ball), start x y, goal x y and switch count. Each switch row gives switch x y, field x y and an initial flag (1 active). Entering a switch with the robot or pushing a ball onto it toggles its field. Pushing requires a free square behind the ball. Avoid active fields and keep balls off the goal.

### Actions and feedback

Print one line containing the entire movement program. Use U,D,L,R for cardinal steps and digits 1–9 to call numbered functions. Append definitions after semicolons, e.g. `11;RD` calls function 1 twice. The native response budget is 1000 ms. The referee interprets the result over at most 1000 turns.
