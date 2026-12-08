# 04 · Gate — runs the build, the repo tests and the acceptance test on a clean copy.

**What this file does:** `gate.py` checks out the task's commit into a fresh worktree and runs three things there. It is the only thing in the system allowed to approve a merge.

```mermaid
flowchart LR
    S[the task's sha] --> W[fresh worktree<br/>detached]
    W --> B[bash build.sh]
    B --> T[repo tests]
    T --> A[acceptance test<br/>acceptance/T1.py]
    A --> J[runs/gate/T1.json<br/>green + the sha it tested]
```

`acceptance/` is what "correct" means for a task, and the worker may not touch it. That is why **T4** (the `percent` bug fix) got through: the repo's own tests were green while the bug was in.
