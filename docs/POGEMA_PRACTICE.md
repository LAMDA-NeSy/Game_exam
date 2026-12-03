# POGEMA practice and holdout evaluation

The `pogema` suite contains the 16-role and 32-role practice-and-submit tasks. `pogema-regression` retains the four-role direct Standard smoke test. Both new tasks retain POGEMA's native default observations, actions, collision rule and finish condition. The public instance seed 0 denotes the batch, and its initial-state digest commits to the ten ordered secret instances. Task practice maps use the reproducible index mapping in `exam_pools.py`.

The benchmark maintainer freezes a private directory outside the checkout with `python exam_pools.py NEW_DIRECTORY` in the pinned simulator environment with its runtime modules available. It excludes the old and development seeds and checks obstacle layouts and complete initial states across both practice sets and both holdouts. Record each printed SHA-256 in the corresponding simulator/verifier instance pair before releasing a new version. Keep this directory for all runs of that version. The current frozen version requires its matching private directory. Set `RCB_POGEMA_HOLDOUTS` to its absolute Docker-host path before launching Harbor. Only the trusted simulator mounts the directory, read-only.

Each candidate is checked in a disposable sandbox. The exercise uses independent role interpreters with fresh processes at every reset. Recording covers each formal game from its initial frame. Harbor collects the sealed source, ten episode directories and the batch verdict from the sim. The verifier checks the ordered manifest commitment and recomputes ISR and CSR for every episode from the arrival ledger. Formal execution errors attributable to the policy earn zero for that episode. Infrastructure failures invalidate the attempt. Practice rewards do not contribute. Replay files and per-episode evidence are intended for post-evaluation review and must stay outside the agent image.

Run the native and isolation tests, repository checks, Harbor oracle and no-submission controls before evaluating an agent. The oracle is a partial-credit local search policy. No changes to the common protocol are needed to run the legacy regression suite.

## Validation of the frozen release

Harbor 0.23.0 ran each control once per task and verified all ten formal episodes.

| Control | Roles | Episodes | Mean ISR | Mean CSR |
|---|---:|---:|---:|---:|
| oracle | 16 | 10 | 0.931250 | 0.60 |
| oracle | 32 | 10 | 0.796875 | 0.10 |
| nop | 16 | 10 | 0.000000 | 0.00 |
| nop | 32 | 10 | 0.000000 | 0.00 |
