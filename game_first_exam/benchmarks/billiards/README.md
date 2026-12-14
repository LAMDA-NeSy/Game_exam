# Billiards Exam

The ranked suite is `billiards-v0.2.1`. It runs all 66 frozen questions in standard mode: 20 three-cushion, 17 Libre, 17 Sagu, and 12 snooker. Each question is a fixed table and one accepted stroke. The agent can observe repeatedly and submit through the public client. There is no reset or practice stroke.

## Ranking and reported metrics

**The leaderboard sorts complete runs by `macro_primary_score` in descending order.** A ranked entry needs one valid result for every question in the 66-question suite. The four papers each contribute one quarter. Questions have equal weight within their own paper. Equal macro scores share a rank.

| Reported metric | Definition |
| --- | --- |
| Single-question score (`exam_fraction`) | Native points divided by the frozen question's maximum, capped at 1. The result also stores raw points, the maximum and the individual components. |
| Question mean (`mean_primary_score`) | The arithmetic mean of the 66 normalized question scores. |
| Four-paper mean (`macro_primary_score`) | The arithmetic mean of the four paper means. This is the ranking score. |
| Full-points rate (`success_rate`) | The fraction of valid questions with raw points at or above their question maximum. |

There are no difficulty weights. Agent timeouts are graded on the accepted episode. An episode with no accepted shot earns zero. Simulator, infrastructure, model-service and evidence failures are invalid runs and require a replacement attempt for the affected question. Partial reports can show observed means while the ranking score stays unavailable.

## Native scoring

| Paper | Questions | Native points and question maximum |
| --- | ---: | --- |
| Three-cushion | 20 | The closest qualifying cue-ball approach to the second object ball earns up to 3 points after the native three-cushion condition. At most 2 ball radii earns 3 points, over 2 and at most 3 earns 2, and over 3 and below 4 earns 1. The scorer accepts 4 radii inclusively, but the engine only records near misses strictly inside that distance. No qualifying approach earns 0. Questions 19 and 20 each add one positional point for a maximum of 4. The other questions have a maximum of 3. |
| Libre | 17 | Contact with both object balls earns 3 points. Each of the three eligible balls positioned in the goal earns 1 more point. Each question has a maximum of 6. |
| Sagu | 17 | Cue-ball contact with both IDs 2 and 3 earns 3 points. The cue ball and those two object balls can earn 1 positional point each. Each question has a maximum of 6. |
| Snooker | 12 | Each non-cue pot earns 3 points on a potting question. Safety questions 8 and 11 award positional points only. The maxima are 1 for question 8, 2 for question 11, 3 for questions 5 and 12, and 4 for the other eight questions. |

Three-cushion tracking selects the stationary object ball when only the cue ball and the other object ball are moving. All cue-ball cushion events count, including repeats before the first collision. Hitting the target before the three hits have registered closes the proximity opportunity. In snooker, potted colors are respotted before position scoring and retain their pot credit on potting questions.

Each position check uses the designated ball's final center and includes the ellipse boundary. Carom and position credit are computed independently. Numeric tolerances and ball events come from the pinned native engine. Raw points can exceed a question's nominal maximum when the native point components allow it. The leaderboard normalizes and caps each question before aggregation.

## Time and execution

The agent has 600 seconds per question. Libre 10, Libre 15, Sagu 1, Sagu 11 and Sagu 14 have 1200 seconds in both v0.2.0 and v0.2.1. Timing, resource limits and the public interface are described in each task's `instruction.md`. Comparisons use matching suite versions, task digests and budgets. Version 0.2.1 revises all 66 prompts and task digests while retaining the v0.2.0 images, physics, observations, scoring and budgets. Report runs under the two prompt versions separately. Earlier 600-second runs are calibration results for the previous task configuration.

```bash
harbor run --game-suite billiards --standard --list

harbor run --game-suite billiards --standard -c configs/harbor/codex-deepseek.json \
  --allow-agent-host api.deepseek.com \
  --plugin game_harbor:GameRecords --job-name billiards-evaluation

harbor run --game-suite billiards --standard --family libre -l 1 \
  -c configs/harbor/oracle.json --plugin game_harbor:GameRecords --job-name billiards-oracle
```

Set the DeepSeek key as described in the [project setup](../../../README.md#deepseek--codex-示例) before the model run.

Use `game-report/summary.json` for the four metrics and per-paper coverage. A family-filtered run is useful for verifying a subset. The ranked run covers all four papers.

## Isolation and native source

The agent receives the public table geometry, ball positions, target zones and documented controls through the client. The simulator runs in a separate service and writes the trusted final state and native shot events. Harbor stops the agent before collecting simulator evidence. The offline verifier binds the evidence to the frozen instance and independently recomputes the score from those events and positions. Reference strokes are reserved for Oracle runs. The rendered replay is a review artifact.

See [SOURCE.json](SOURCE.json) for the exact upstream commit and source archive. The evaluator uses the upstream TypeScript engine with Mathavan cushion physics at a 1/512-second step. It settles the initial snooker rack before opening the task, as the browser does during aiming. Upstream example shots for three-cushion questions 12 and 16 earn 0/3 and 1/3 in the pinned evaluation. Their Oracle entries are marked partial.

Third-party layouts and the standalone engine and bridge retain GPL-3.0. The build checks the upstream archive hash and compiles the separately running engine. Distributors of the simulator image should provide the corresponding pinned upstream archive, `native/engine.ts`, package files and `native/source.sh` with the [license](native/LICENSE).
