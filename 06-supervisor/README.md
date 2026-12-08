# 06 · Supervisor — every 5 seconds: requeue dead workers' tasks, then write one digest.

**What this file does:** `supervisor.py` sweeps the queue on a timer, puts back any task whose worker disappeared, and keeps one digest up to date.

```mermaid
flowchart LR
    T[every 5 seconds] --> S{claimed<br/>and lease expired?}
    S -- yes --> R[back to waiting<br/>+ a REQUEUE line]
    S -- no --> D
    R --> D[write digest.md]
    D --> T
```

This is what finished **T3**: the worker died holding it, 25 seconds later the task was back in the queue, and another worker did it from the start.
