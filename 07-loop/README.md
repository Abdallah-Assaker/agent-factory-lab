# 07 · Loop — wires the steps together and runs two workers at once.

**What this file does:** `loop.py` runs the whole pipeline per task and keeps several workers going, with the supervisor beside them. `setup.py` builds the starting state.

```mermaid
flowchart LR
    W1[worker-1] --> P1[reviewer] --> G1[gate] --> M1[merge]
    W2[worker-2] --> P2[reviewer] --> G2[gate] --> M2[merge]
    SUP[supervisor<br/>every 5s] -.-> Q[(queue)]
    W1 -.-> Q
    W2 -.-> Q
    M1 --> MAIN[(main)]
    M2 --> MAIN
```

```bash
bash 07-loop/start.sh 5       # set up and run for 5 minutes
python3 07-loop/status.py     # where the queue is right now
cat logs/digest.md            # the digest
```
