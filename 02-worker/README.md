# 02 · Worker — claims one task, writes code in its own worktree, commits, hands over.

**What this file does:** `worker.py` takes a single task, works in a separate copy of the repo, writes the files, and makes one commit. It does not test, judge or merge.

```mermaid
flowchart LR
    Q[tasks.json] --> C[claim<br/>25s lease]
    C --> W[git worktree<br/>runs/T1-worker-1]
    W --> P[propose.py<br/>writes the files]
    P --> K[git commit]
    K --> R[in_review]
```

**The line that turns it into a real model** (end of `propose.py`):

```python
PROPOSER = scripted_propose
# PROPOSER = llm_propose      # <- swap this line
```

`llm_propose` is ready with the same contract: it sends the task and the files to DeepSeek and takes back `{path: content}`. The key comes from `DEEPSEEK_API_KEY`.
