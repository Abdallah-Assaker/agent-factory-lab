# Status: a small table showing where every task is right now.
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "01-queue"))
import queue as q  # noqa: E402

state = q.snapshot()["tasks"]
for tid in sorted(state):
    t = state[tid]
    print("%s  %-9s attempts %d  %s" % (tid, t["state"], t["attempts"],
                                       (t["note"] or t["title"])[:70]))
print()
print("digest: logs/digest.md | stops: logs/escalations.md")
