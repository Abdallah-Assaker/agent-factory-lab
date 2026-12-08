# 09 · Real logs — copied from the run on 8 December 2026, unedited.

**What this file does:** this is the evidence, not a description of it.

| File | What it is |
|---|---|
| `factory.jsonl` | every event: `ts actor event task msg` |
| `digest.md` | the digest the supervisor wrote at the end of the run |
| `escalations.md` | what stopped and needs a decision |
| `gate/T1.json` | one gate result: the steps, the return codes, the sha |
| `review/T5.json` | one reviewer rejection, with its reasons |
| `toy-main-graph.txt` | `git log --graph` of the toy repo after the run |

```mermaid
flowchart LR
    L[factory.jsonl] --> G1[grep MERGED]
    L --> G2[grep REQUEUE]
    L --> G3[grep ESCALATE]
    L --> D[digest.md]
```

Four commands worth knowing:

```bash
grep MERGED   logs/factory.jsonl
grep REQUEUE  logs/factory.jsonl
grep ESCALATE logs/factory.jsonl
grep GATE     logs/factory.jsonl
```
