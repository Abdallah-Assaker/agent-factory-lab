# READING-ORDER — the order, and one rule: no code before the first run.

**What this file does:** it gives the reading order, what not to touch yet, and the first safe change to try.

## If you do not know what an agent, a queue or a gate is

1. Open [`00-start-here/README.md`](00-start-here/README.md). Ten words, one line each, and next to each one the file that implements it.
2. Run the thing before you read any code:

   ```bash
   bash 07-loop/start.sh 5
   ```

3. Look at the last table: four tasks `done`, one `stopped`. Notice T3 (ran twice) and T5 (stopped).
4. Then come back here.

## After you have watched it run

| # | Read first | What you will understand | Minutes |
|---|---|---|---|
| 01 | [`01-queue/README.md`](01-queue/README.md) | how a task is claimed and never given to two workers | 2 |
| 02 | [`02-worker/README.md`](02-worker/README.md) | what the worker does, and where the code is written | 2 |
| 03 | [`03-reviewer/README.md`](03-reviewer/README.md) | who says `no`, and when | 2 |
| 04 | [`04-gate/README.md`](04-gate/README.md) | the only thing that can approve a merge | 2 |
| 05 | [`05-merge/README.md`](05-merge/README.md) | how a merge gets refused | 1 |
| 06 | [`06-supervisor/README.md`](06-supervisor/README.md) | who puts a dead worker's task back | 2 |
| 07 | [`07-loop/README.md`](07-loop/README.md) | how the pieces are wired together | 2 |
| 09 | [`09-logs/factory.jsonl`](09-logs/factory.jsonl) | the real log, line by line | 3 |

Every module has a README with a diagram next to the code it describes.

## Do not touch yet

- `03-reviewer/`, `04-gate/`, `05-merge/`: these are the parts that stop you. Change them and nothing stops you any more.
- `08-toy/tests/`: this is the truth the gate measures against. The worker may not touch it, and neither should you at first.
- `01-queue/tasks.json`: if you change a `spec`, change the matching acceptance test in `04-gate/acceptance/`, or the task will pass while being wrong.

## First safe change

1. Add `T6` to `01-queue/tasks.json` (same shape as `T1`) and `04-gate/acceptance/T6.py`.
2. `bash 07-loop/start.sh 5`
3. Watch it go through on its own in `logs/factory.jsonl`.

Want to see a refusal? Make the `spec` of `T6` delete `tests/test_calc.py` and watch the reviewer say no.
