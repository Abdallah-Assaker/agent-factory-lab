# 08 · Toy repo — the small project the factory works on.

**What this file does:** this is the repo the workers change. `setup.py` copies it to `runs/toy` and gives it a fresh git, so every run starts from the same place.

```mermaid
flowchart LR
    A[calc.py<br/>add · sub · percent] --> T[tests/test_calc.py<br/>repo tests]
    A --> B[build.sh<br/>the build]
    O[ops/*.py<br/>workers add files here] --> A
```

It carries a deliberate bug: `ops/percent.py` returns `0.25` instead of `25.0`, and the repo's own tests do not catch it. Task **T4** fixes it, and the acceptance test in `04-gate/acceptance/T4.py` is what proves the fix.
