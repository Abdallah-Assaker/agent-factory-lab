# 00 · Start here — this module exists so you can watch the factory run before you read any code.

You do not need to know anything before this page.

## 1) Run it first

```bash
bash 07-loop/start.sh 5
```

About a minute. Five tasks. Nothing to configure.

## 2) What you will see

Real lines from the run saved in `09-logs/factory.jsonl`:

```text
23:25:08 worker-2   CLAIM       T1  attempt 1, lease 25s
23:25:08 worker-2   WORKTREE    T1  runs/T1-worker-2
23:25:08 worker-2   WRITE       T1  ops/mul.py (62 bytes)
23:25:08 worker-2   COMMIT      T1  b06ef695 | 1 file changed, 5 insertions(+)
23:25:08 reviewer   REVIEW      T1  yes | clean
23:25:08 gate       GATE        T1  green
23:25:09 merge      MERGED      T1  main @ 0138a14
```

And at the end, this table:

```text
T1  done      attempts 1
T2  done      attempts 1
T3  done      attempts 2
T4  done      attempts 1
T5  stopped   attempts 1  reviewer said no: deleted file: tests/test_calc.py
```

Two things to notice in it:

- **T3 ran twice.** The worker was killed while it held the task, and nobody restarted it by hand. After 25 seconds the claim expired, the supervisor put the task back in the queue (`REQUEUE`), and another worker did it from the start.
- **T5 stopped.** The worker deleted the test file, the reviewer said `no`, and nothing was merged (`ESCALATE`). That is the whole job of the reviewer.

## 3) The words you will hear

| Word | What it means | Where it lives |
|---|---|---|
| agent | a program that takes a task and works on it alone, with nobody clicking anything | `02-worker/worker.py` |
| task | one small piece of work, like "add a multiply function" | `01-queue/tasks.json` |
| queue | the list of tasks and the state each one is in | `01-queue/queue.py` |
| claim / lease | a worker reserves a task for 25 seconds. If it dies, the reservation runs out and the task goes back | `01-queue/queue.py` -> `claim()` |
| worker | the thing that writes the code, in its own copy of the repo | `02-worker/worker.py` |
| reviewer | reads the change and answers yes or no. It never edits code | `03-reviewer/reviewer.py` |
| gate | runs the build and the tests. Nothing else may approve a merge | `04-gate/gate.py` |
| merge | puts the worker's change into `main`, and refuses if the gate is not green | `05-merge/merge.py` |
| escalation | when something stops and needs your decision, it is written to a file | `01-queue/esc.py` -> `logs/escalations.md` |
| supervisor | every few seconds it requeues a dead worker's task and writes the digest | `06-supervisor/supervisor.py` |

## 4) One thing to know before you go on

The worker here is scripted, not a language model: it builds the code from the task spec, with no network and no cost.

To use a real model, open `02-worker/propose.py` and swap the last two lines:

```python
PROPOSER = scripted_propose
# PROPOSER = llm_propose
```

Nothing else changes, because both return the same thing: `{file path: new content}`.

## 5) Next

`READING-ORDER.md`. The first module to read is `01-queue`.
