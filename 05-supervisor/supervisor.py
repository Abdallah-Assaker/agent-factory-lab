# المشرف: كل شوية يرجّع المهام اللي عاملها مات وسبها، ويكتب دايجست واحد.
"""المشرف: بيعدّي كل شوية، بيرجّع المهام اللي عاملها مات وسبها، وبيكتب الدايجست.

ده اللي بيخلي المنظومة تكمل لوحدها بالليل بدل ما تقف مستنية حد.
"""
import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
import esc  # noqa: E402
import log  # noqa: E402
import queue as q  # noqa: E402

DIGEST = os.path.join(ROOT, "logs", "digest.md")


def digest():
    state = q.snapshot()["tasks"]
    order = ["waiting", "claimed", "in_review", "done", "stopped"]
    counts = {k: sum(1 for t in state.values() if t["state"] == k) for k in order}
    events = log.tail(400)
    merged = [e for e in events if e["event"] == "MERGED"]
    requeued = [e for e in events if e["event"] == "REQUEUE"]
    lines = []
    lines.append("# دايجست الفاكتوري")
    lines.append("")
    lines.append("آخر تحديث: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    lines.append("")
    lines.append("## الحالات")
    lines.append("")
    for k in order:
        lines.append("- %s: **%d**" % (k, counts[k]))
    lines.append("")
    lines.append("## المهام")
    lines.append("")
    lines.append("| المهمة | الحالة | محاولات | ملاحظة |")
    lines.append("|---|---|---|---|")
    for tid in sorted(state):
        t = state[tid]
        lines.append("| %s | %s | %d | %s |" % (tid, t["state"], t["attempts"],
                                                 (t["note"] or t["title"])[:70]))
    lines.append("")
    lines.append("## محتاج قرارك")
    lines.append("")
    stopped = [t for t in state.values() if t["state"] == "stopped"]
    if stopped:
        for t in stopped:
            lines.append("- **%s** %s — %s" % (t["id"], t["title"], t["note"]))
    else:
        lines.append("- مفيش حاجة واقفة.")
    lines.append("")
    lines.append("## أرقام من اللوج")
    lines.append("")
    lines.append("- دمجات تمت: %d" % len(merged))
    lines.append("- مهام رجعت للطابور بعد ما الحجز خلص: %d" % len(requeued))
    lines.append("")
    lines.append("## آخر سطور اللوج")
    lines.append("")
    lines.append("```")
    for e in events[-14:]:
        lines.append("%s %-10s %-11s %-3s %s" % (e["ts"][11:], e["actor"], e["event"],
                                                 e["task"], e["msg"][:90]))
    lines.append("```")
    text = "\n".join(lines) + "\n"
    os.makedirs(os.path.dirname(DIGEST), exist_ok=True)
    old = open(DIGEST, encoding="utf-8").read() if os.path.exists(DIGEST) else ""
    if old != text:
        with open(DIGEST, "w", encoding="utf-8") as f:
            f.write(text)
    return text


def sweep():
    for t in q.requeue_stale():
        log.ev("supervisor", t["id"], "REQUEUE", "الحجز خلص والعامل سايبها، رجعت waiting")
    for t in q.snapshot()["tasks"].values():
        if t["state"] == "waiting" and t["attempts"] >= 3:
            q.update(t["id"], state="stopped", note="فشلت 3 مرات، محتاجة قرار")
            esc.stop(t["id"], t["title"], "فشلت 3 مرات")
    digest()


def run(interval, should_stop):
    """الحلقة نفسها. loop.py بينداها في ثريد، وmain بينداها لوحدها."""
    log.ev("supervisor", "-", "START", "كل %ds" % interval)
    while not should_stop():
        sweep()
        time.sleep(interval)
    log.ev("supervisor", "-", "STOP", "خلصت")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=int, default=5)
    ap.add_argument("--minutes", type=int, default=0, help="0 = يفضل شغال")
    a = ap.parse_args()
    deadline = time.time() + a.minutes * 60 if a.minutes else None
    run(a.interval, lambda: bool(deadline and time.time() >= deadline))
    return 0


if __name__ == "__main__":
    sys.exit(main())
