# 05 · Merge — refuses unless the gate is green and the reviewer said yes on the same commit.

**What this file does:** `merge.py` checks three things before it touches `main`: the reviewer said `yes`, the gate is green, and the gate tested the same commit that is about to be merged.

```mermaid
flowchart TD
    A[review yes?] -- no --> X[REFUSE]
    A -- yes --> B[gate green?]
    B -- no --> X
    B -- yes --> C[gate.sha == branch head?]
    C -- no --> X[approval is void]
    C -- yes --> M[git merge --no-ff<br/>under a lock]
    M --> D[done]
```

The merge runs under a lock (`runs/.merge.lock`) so two workers never merge into the same repo at the same moment.
