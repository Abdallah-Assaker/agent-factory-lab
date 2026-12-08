# 01 · Queue — one state per task, one owner at a time, and a reservation that expires.

**What this file does:** `queue.py` holds the state of every task, hands a task to one worker for a fixed time, and makes sure two workers never take the same one.

```mermaid
stateDiagram-v2
    [*] --> waiting
    waiting --> claimed: claim(owner, lease)
    claimed --> in_review: worker committed
    claimed --> waiting: lease expired, supervisor requeued
    in_review --> done: green gate + merge
    in_review --> stopped: reviewer said no, or gate red twice
```

| File | One line |
|---|---|
| `queue.py` | the states, `claim()`, `requeue_stale()`, the `flock` lock and the atomic write |
| `log.py` | every event becomes one JSON line in `logs/factory.jsonl` and one line on screen |
| `esc.py` | when a task stops, it is written to `logs/escalations.md` |
| `tasks.json` | the five starting tasks, each with a `spec` the worker turns into code |
