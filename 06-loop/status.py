# الحالة: جدول صغير يقول كل مهمة وصلت فين.
"""عرض سريع: الطابور دلوقتي فين، وإيه اللي واقف."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
import queue as q  # noqa: E402

state = q.snapshot()["tasks"]
for tid in sorted(state):
    t = state[tid]
    print("%s  %-9s محاولات %d  %s" % (tid, t["state"], t["attempts"],
                                       (t["note"] or t["title"])[:70]))
print()
print("الدايجست: logs/digest.md | الوقفات: logs/escalations.md")
