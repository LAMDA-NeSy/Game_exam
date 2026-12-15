# The Wisdom and/or Madness of Crowds

The simulator uses Nicky Case's [original game](https://github.com/ncase/crowds)
at commit `9c475822142b6457767c94481b3ad66766e94bf1` under CC0.
The custom scenarios run its Sim, Peep and Connection classes in Node.
The headless bridge drains the animation callbacks after each synchronous round.

## Coding tasks

Each of the [15 tasks](../../tasks/crowds/README.md) has one frozen opening.
The agent writes a program that reads the public structured observation and
uses the Python client. It has 180 seconds, a decision limit of `budget + 3`
and no reset. Send `pick N` to toggle a zero-based option index. At capacity,
a new selection consumes a decision without changing the existing choices.
One `run` submits the plan for all cases or meetings and ends the episode.

| Theme | Shared choice | Full-credit requirement |
|---|---|---|
| Reach | Add edges | Reach the required people by the deadline and avoid spillover |
| Cut | Remove edges | Protect designated people and retain required activations |
| Seed | Activate eligible people before round one | Reach the designated audience while respecting protected groups |
| Accord | Add edges | Promote required adoptions while protecting others |
| Panel | Select representatives | Every motion in every meeting receives two or three supporting votes |

Reach, cut, seed and accord use one undirected graph per task. Each case
specifies initial activations, a fractional threshold and a round deadline.
A person with neighbors adopts permanently when the active share meets or
exceeds the threshold. All decisions use the previous round's state.
By the deadline, all required people must be active and all protected people
must remain inactive. A case must satisfy both conditions to count.

Each panel motion lists five signed, one-based speaker numbers. A positive
number supports the motion if that person is selected. A negative number
supports it if that person is unselected. The two viewpoints spread on
separate five-speaker stars with a two-fifths listener threshold. Symmetry
lets the engine reuse the six native outcomes for zero through five speakers.
The meeting counts only if both viewpoints reach the listener on every motion.

## Difficulty

Reach and Cut start with short practice tasks. Seed and Accord open with
seven cases sharing a single plan. These four themes then progress to 12
and 14 cases respectively. Panel progresses from four to five to six meetings.
Only designated outcomes matter. Intermediate activations are free unless
the case explicitly constrains them.

- Reach extends a warning network while preserving groups that would remain
  unaffected without the new links.
- Cut blocks a cascade and keeps required routes working.
- Seed restricts initial selection to a public candidate list. All three
  tasks test outcomes on people outside that list.
- Accord needs both new activations and prevention of existing spillover.
- Panel requires one delegation to satisfy 32, 54 or 58 motions per meeting.

The 180-second clock and case-level scoring rule stay fixed. The upstream
JavaScript files differ only in whitespace.

## Scoring and verification

The primary score `coverage` is the fraction of complete cases or meetings
passed after submission. Unsubmitted plans earn zero. The binary `win` and
success flag require full coverage. The suite averages task scores equally.
The isolated Python verifier reconstructs the edited graph and calculates
each simultaneous wave using integer comparisons. For panel tasks it
recomputes vote counts from the selected people and checks every meeting.
Both paths check the result list and aggregate against the native evidence.

List the tasks with `harbor run --game-suite crowds --standard --list`.
Run `bash game_first_exam/tests/benchmarks/crowds/verify_harbor.command` to
check all 15 reference plans, a zero-score control and their recordings.
The native tests also check non-reference plans, toggle behavior, partial
credit, signed speaker numbers and modified evidence. Older demos illustrate
the previous suite.
