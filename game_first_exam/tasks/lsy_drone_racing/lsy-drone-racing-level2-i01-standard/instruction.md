# LSY Drone Racing · Level 2

**Task.** Write a Python controller for a simulated drone. Fly through five directed gate crossings in order as fast as possible. You can practice on Level 0 and on courses you make yourself. Your final program runs in 20 separate Level 2 races.

## Rules

- **Practice freely.** Restart as often as you like within the time budget. You may generate maps, vary dynamics, build your own simulator, train models, test and tune offline. Practice runs earn no points.
- **Expect variation.** Level 0 has a fixed nominal course and vehicle parameters, with action and dynamics noise. Level 2 keeps the nominal layout and crossing order. Starting position and orientation, mass, inertia, gate positions and orientations, and obstacle positions can change between races. The course is not regenerated from scratch.
- **Use public information.** Do not use web search or retrieval tools. You may use any data you generate yourself. For the provided game, use only the published configuration and client feedback. Do not access hidden simulator state, private seeds, evaluation data or the grader.
- **Save your entry.** Put `controller.py` in `/app/output/submission/` along with any local modules and data files it needs. The entire directory is captured when you finish or time runs out, whichever comes first. No submit command is required. An absent or unloadable entry cannot qualify.
- **One entry for all 20 races.** Each race starts a fresh process using the same read-only submission. Use paths relative to `__file__` for bundled data. You may keep state during a race. Use only regular files and directories. You cannot retry a scored race, change your entry or share state between races.

## Scoring

Finish at least **10 of 20** races to qualify. Among qualifying entries, lower **mean simulated time over finished races** wins. A failed race reduces your finish count and contributes no time to the mean. Ties share a rank.

A race finishes successfully if the controller completes its callbacks without errors and the final observation has `n_gates_passed == len(gate_sequence)`. Each accepted action advances simulation by 0.02 seconds. The first action is timestamped at zero. If the race ends after N actions, its recorded time is `(N - 1) / 50` seconds. Practice time and wall-clock execution speed do not enter this mean.

## Client (`/app/game_client.py`)

```python
import numpy as np
from game_client import GameClient

game = GameClient()
print(game.spec())                         # practice options, frequency and limits
course = game.level0()                     # editable copy of the public practice configuration
print(course["track"]["gate_order"])       # [1, 2, 3, 4, 2]
# course["track"]["gates"][0]["pos"][0] += 0.03  # optional map edit in metres
obs, info = game.reset(course, seed=77)    # optional practice seed, new run
print(obs["gate_sequence"], obs["pos"])    # zero-based gate IDs and current position
print(obs["gates_visited"])                # which gate poses have been observed

# One example command using the observed pose, with zero rates.
action = np.zeros(16, dtype=np.float32)
action[:3], action[9:13] = obs["pos"], obs["quat"]
obs, reward, terminated, truncated, info = game.step(action)
print(obs["n_gates_passed"], reward, terminated, truncated)
```

The practice service holds one active run shared by all clients. `game.reset()` starts a new Level 0 run. `game.reset(course)` replaces the active run with your edited course. Call `reset` before the first step. The first reset or step after a layout change may take longer. Edit `track.gates` (pos, rpy), `track.obstacles` (pos) and `track.gate_order` in this dictionary. Angles in rpy are roll, pitch and yaw in radians. The service accepts 1–32 gates, 1–64 obstacles and 1–128 crossings. You can change the single starting pose and velocity in `track.drones`. Leave `randomize` and the course bounds unchanged. Pose, velocity and offset components must be finite with absolute value at most 100.

For custom randomization use `course["offsets"][field] = [lower, upper]`. The lower and upper lists give additive uniform bounds per component. Use one component for `drone_mass` (kg), three for `drone_inertia` (kg m², per column), `drone_pos`, `gate_pos`, `obstacle_pos` (m), `drone_rpy` or `gate_rpy` (rad). Choose physically valid values. The practice request must fit in 64 KiB.

The track uses signed, one-based gate numbers. Zero is invalid. A negative number requests a reverse crossing. A configuration rejected by the practice service raises `ValueError`. The service does not check whether a course is feasible. You can also run your own simulations independently. Pass a positive integer below 2³¹ as `seed` or omit it for a random run. Only what you print or inspect is shown to you.

### Observations

Practice returns `(obs, info)` on reset and `(obs, reward, terminated, truncated, info)` on a step. The controller receives a dictionary of NumPy values. Positions (m) and linear velocities (m/s) use the world frame with z up. Angular velocities (rad/s) use the body frame. Quaternions use `[x, y, z, w]` order and rotate local vectors into the world frame. Shapes below are for the supplied course.

| Field | Meaning |
| --- | --- |
| `pos`, `quat`, `vel`, `ang_vel` | Drone position (3), orientation (4), linear velocity (3) and angular velocity (3). |
| `n_gates_passed` | Number of completed crossings, from 0 to 5. |
| `gate_sequence`, `gate_sequence_direction` | Five zero-based IDs `[0, 1, 2, 3, 1]` and five signs. The second gate counts twice at different points in the sequence. |
| `gates_pos`, `gates_quat`, `gates_visited` | Gate centres (4×3), orientations (4×4) and detection flags (4). |
| `obstacles_pos`, `obstacles_visited` | Obstacle positions (4×3) and detection flags (4). Each vertical obstacle extends downwards from its reported position. |

Before detection, object poses are nominal. When horizontal distance to an object is strictly below 0.7 m, its actual pose becomes visible and stays known for the rest of that race. A detection flag does not mean a gate has been passed.

### Actions and feedback

Define exactly one subclass of `lsy_drone_racing.control.Controller` in `controller.py`. Place the entry at the root of your submission directory. The evaluator constructs it with `(obs, info, config)` at the start of each race. The public configuration exposes only `config.env.freq` (50 Hz), `config.env.control_mode` (`"state"`), `config.env.sensor_range` and the nominal `config.env.track`. Read configuration sections as attributes. Gate and obstacle lists contain dictionaries, for example `config.env.track.gates[0]["pos"]`. The physics simulation runs at 500 Hz. The initial and step `info` dictionaries are empty. In practice, your code calls `game.step` directly. In evaluation, the runner calls your controller and advances the simulator.

```python
from lsy_drone_racing.control import Controller

class Entry(Controller):
    def compute_control(self, obs, info=None):
        # Replace this line with your own command.
        raise NotImplementedError

    def step_callback(self, action, obs, reward, terminated, truncated, info):
        return False  # continue unless the simulator ends the race
```

Return a flat numeric array of 16 values. They must be finite after conversion to float32. These are targets for the simulated controller. Use world position, velocity, acceleration (m/s²), a unit quaternion and body angular velocity in this order. Only the yaw of the target quaternion is used.

```text
x y z   vx vy vz   ax ay az   qx qy qz qw   wx wy wz
```

A practice step rejected for an incorrect length or non-finite values raises `ValueError` without advancing the simulator. If a response is lost, start a fresh practice run. Call `reset` before stepping again after a run ends. The simulator waits for each command. Only the next required crossing counts. In the gate's local frame, direction +1 crosses from negative x to positive x through the opening. Direction −1 reverses this. The two local x coordinates must have strictly opposite signs. At the linearly interpolated crossing of the gate plane, both local |y| and |z| must be strictly below 0.225 m. This test checks the centre point. The physical opening is 0.40 m square. Contact with the frame or stand is checked separately.

A collision or leaving the course bounds can end a race. A final observation may show a disabled drone below the course. The course bounds are in `config.env.track.safety_limits`.

After each evaluation step, `step_callback` receives the command and updated feedback. Return a boolean. The base implementation returns `True`, which stops your race. Override it to continue. On normal exit the evaluator calls `episode_callback()` and then `episode_reset()`.

The native reward is −1 when all crossings are complete and 0 otherwise. Ranking uses finishes and times. The termination flag can lag behind the final crossing. Check `n_gates_passed` before indexing `gate_sequence`. Returning `True` from the callback ends the race on the current step.

Stop a practice run when `terminated` or `truncated` is true. In evaluation, either flag or a true callback result ends the race. Each race allows up to **1,500 actions**. The final crossing can count on the last step. Invalid actions, program errors or exceeding execution limits fail that race.

The scoring environment provides Python 3.12, NumPy 2.5.2, SciPy 1.18.0, the controller base class and your submitted files. The practice client is unavailable there. The single-threaded scoring worker has 1.5 GiB of address space and read-only files. Each race allows 5 wall seconds for import and construction, 2 per control or feedback call and 2 for both exit callbacks together. All calls combined have 20 wall seconds, excluding simulator time. The control loop has 10 CPU seconds and the process has 15 CPU seconds in total. It cannot start subprocesses or access the network.

## External material
You may use the installed tools and libraries, write simulations, generate data and train locally. Network access is limited to model API hosts for inference. Do not use web search, browsing, external retrieval, online solutions or remote tools, including through a model API. Package downloads are unavailable. See `/app/controller-requirements.txt` for the submission libraries.

## Resources
Your container: **4 CPUs**, **4 GiB of memory**, **256 processes and threads** and **4 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

Development and practice share one wall clock from session start, including setup and tool calls. Check `deadline_utc` and `time_left_s` in `/run/rcb-limits/usage.json`. Save your entry before the cutoff. The 20 official races run separately after collection.
