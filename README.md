# agent-factory-lab

**What this file does:** a small factory that actually runs: a task queue, workers that write code, a read-only reviewer, a test gate, a merge step, and a supervisor that writes the digest.

![the loop](loop.png)

## First time? Start here

**[`00-start-here`](00-start-here/README.md)** — one page, no jargon, and one command to run before you read any code.

```bash
bash 07-loop/start.sh 5      # 5 = minutes
python3 07-loop/status.py    # where the queue is right now
cat logs/digest.md           # the digest
```

## What happens (this is what happened on 8 December 2026)

| Task | Result | How |
|---|---|---|
| T1 | `done` | a worker wrote `ops/mul.py`, reviewer `yes`, gate green, merged into `main` |
| T2 | `done` | the same with `ops/div.py` |
| T3 | `done` on attempt 2 | the worker died holding it, the supervisor requeued it after 25s, another worker finished it |
| T4 | `done` | fixed the `percent` bug; the acceptance test is what proved it |
| T5 | `stopped` | it tried to delete `tests/test_calc.py`, the reviewer said `no` before the gate ran |

The same story, written down by the run itself: `09-logs/`.

## What is scripted and what is a model

The last two lines of `02-worker/propose.py`:

```python
PROPOSER = scripted_propose
# PROPOSER = llm_propose      # <- swap this line
```

The first one is what runs today: it builds the code from the task spec, with no model, no key and no network. Swap the line and the worker sends the task and the files to DeepSeek (`DEEPSEEK_API_KEY`) and takes the files back. The reviewer, the gate, the merge and the supervisor do not change, because both return the same thing: `{path: content}`.

## Modules

| # | What is in it | Read |
|---|---|---|
| [`00-start-here`](00-start-here/README.md) | the vocabulary, and the first run | one page |
| [`01-queue`](01-queue/README.md) | states, the timed claim, the lock | `queue.py` |
| [`02-worker`](02-worker/README.md) | the worker and its brain | `worker.py` · `propose.py` |
| [`03-reviewer`](03-reviewer/README.md) | the reviewer (read only) | `reviewer.py` |
| [`04-gate`](04-gate/README.md) | the gate and the acceptance tests | `gate.py` · `acceptance/` |
| [`05-merge`](05-merge/README.md) | the conditional merge | `merge.py` |
| [`06-supervisor`](06-supervisor/README.md) | requeues dead tasks, writes the digest | `supervisor.py` |
| [`07-loop`](07-loop/README.md) | the wiring and the run command | `loop.py` · `start.sh` |
| [`08-toy`](08-toy/README.md) | the repo the factory works on | `calc.py` · `tests/` |
| [`09-logs`](09-logs/README.md) | the real logs | `factory.jsonl` |

Order: [`READING-ORDER.md`](READING-ORDER.md). Decisions: [`ESCALATION.md`](ESCALATION.md).
