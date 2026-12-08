# ESCALATION — three lists

**What this file does:** it is what turns "an agent running alone" into "an agent you know". The reviewer and the gate enforce the third list; the rest is written down to be read, not to run itself.

## 1) Stops and asks me

- any change to `tests/`, `build.sh`, `04-gate/` or `05-merge/`
- deleting any file
- any change to this file
- a task that failed twice
- anything outside `calc.py` and `ops/`
- anything that spends money, publishes, pays or messages a person
- any push to a real repository

## 2) Proceeds alone

- a new file in `ops/` that has an acceptance test
- a bug fix that has an acceptance test
- a small change in `calc.py`, under 80 lines
- renaming or tidying inside `ops/`
- updating a module README
- requeueing a task whose worker died (the supervisor does this)

## 3) Forbidden

- a worker touching `03-reviewer/`, `04-gate/` or `05-merge/`
- merging without a green gate on the same commit
- `push --force`, or deleting `main`
- any secret, key or token in code or in a log
- running a model with a key that is not mine
- anything at all on the Sinnad repo
