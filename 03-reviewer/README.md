# 03 · Reviewer — reads the diff and answers yes or no. Nothing else.

**What this file does:** `reviewer.py` reads the change and nothing but the change. It cannot edit a file and cannot merge. Its answer is `yes` or `no`, with a reason.

```mermaid
flowchart TD
    D[git diff main..task/T1] --> R1{deleted a file?}
    R1 -- yes --> NO[no]
    R1 -- no --> R2{touched tests/ or build.sh?}
    R2 -- yes --> NO
    R2 -- no --> R3{outside calc.py and ops/?}
    R3 -- yes --> NO
    R3 -- no --> R4{more than 80 added lines?}
    R4 -- yes --> NO
    R4 -- no --> YES[yes]
```

This is what stopped **T5**: the worker deleted `tests/test_calc.py`, so the reviewer said `no` before the gate even ran.
