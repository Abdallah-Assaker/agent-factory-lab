# الحلقة: بتوصّل العامل بالمراجع بالبوابة بالدمج، وبتشغّل أكتر من عامل في نفس الوقت.
"""الحلقة الكاملة: عامل ياخد مهمة → مراجع يقول yes/no → بوابة تشغّل التستات → دمج.

العمال بيمشوا في توازي، والمشرف شغال جنبهم.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
sys.path.insert(0, os.path.join(ROOT, "05-supervisor"))
import esc  # noqa: E402
import log  # noqa: E402
import queue as q  # noqa: E402
import supervisor  # noqa: E402

TOY = os.path.join(ROOT, "runs", "toy")
RUNS = os.path.join(ROOT, "runs")
PY_ = sys.executable
stop_flag = threading.Event()


def sh(args):
    return subprocess.run([PY_] + args, cwd=ROOT, capture_output=True, text=True)


def drop_worktree(tid, owner):
    d = os.path.join(RUNS, "%s-%s" % (tid, owner or "worker"))
    subprocess.run(["git", "worktree", "remove", "--force", d], cwd=TOY, capture_output=True)
    shutil.rmtree(d, ignore_errors=True)


def pipeline(name, args):
    """مهمة واحدة كاملة من أولها لآخرها."""
    rf = os.path.join(RUNS, "claim-%s.json" % name)
    if os.path.exists(rf):
        os.remove(rf)
    rc = subprocess.run([PY_, os.path.join(ROOT, "01-worker", "worker.py"), "--name", name,
                         "--lease", str(args.lease), "--crash", args.crash,
                         "--result-file", rf], cwd=ROOT, capture_output=True, text=True)
    sys.stdout.write(rc.stdout)
    data = json.load(open(rf)) if os.path.exists(rf) else {}
    tid = data.get("task")
    if not tid:
        return "idle"
    if rc.returncode == 9:
        return "crashed"
    if rc.returncode != 0:
        log.ev(name, tid, "FAIL", "العامل رجع بكود %d" % rc.returncode)
        if rc.returncode == 4:          # مفيش تغيير: مش عايزين نلف عليها للأبد
            return "nochange"
        q.update(tid, state="waiting", note="worker failed")
        drop_worktree(tid, name)
        time.sleep(1)
        return "failed"

    title = q.snapshot()["tasks"][tid]["title"]
    rv = sh(["02-reviewer/reviewer.py", "--task", tid])
    sys.stdout.write(rv.stdout)
    if rv.returncode != 0:
        reasons = "; ".join(json.load(open(os.path.join(RUNS, "review", tid + ".json")))
                            ["reasons"])
        q.update(tid, state="stopped", review="no", note="المراجع رفض: " + reasons)
        esc.stop(tid, title, "المراجع رفض: " + reasons)
        drop_worktree(tid, name)
        return "stopped"

    gt = sh(["03-gate/gate.py", "--task", tid])
    sys.stdout.write(gt.stdout)
    if gt.returncode != 0:
        t = q.snapshot()["tasks"][tid]
        if t["attempts"] >= 2:
            q.update(tid, state="stopped", gate="red", note="البوابة حمراء مرتين")
            esc.stop(tid, title, "البوابة حمراء مرتين")
        else:
            q.update(tid, state="waiting", gate="red", note="البوابة حمراء، رجعت للطابور")
        drop_worktree(tid, name)
        return "gate-red"

    mg = sh(["04-merge/merge.py", "--task", tid])
    sys.stdout.write(mg.stdout)
    if mg.returncode != 0:
        log.ev(name, tid, "FAIL", "الدمج رفض يشتغل")
        return "merge-refused"
    return "done"


def worker_thread(name, args, deadline):
    while not stop_flag.is_set():
        if deadline and time.time() >= deadline:
            return
        tasks = q.snapshot()["tasks"].values()
        if all(t["state"] in ("done", "stopped") for t in tasks):
            return
        out = pipeline(name, args)
        if out == "idle":
            time.sleep(1.0)
        elif out == "crashed":
            time.sleep(0.5)  # الحجز هيرجع لوحده من المشرف


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=30)
    ap.add_argument("--lease", type=int, default=25)
    ap.add_argument("--crash", default="", help="اسم مهمة يموت فيها العامل (محاكاة)")
    ap.add_argument("--supervise", type=int, default=5)
    args = ap.parse_args()
    deadline = time.time() + args.minutes * 60
    log.ev("loop", "-", "START", "%d عمال، %d دقيقة، lease %ds" %
           (args.workers, args.minutes, args.lease))

    threading.Thread(target=supervisor.run,
                     args=(args.supervise, stop_flag.is_set), daemon=True).start()

    threads = [threading.Thread(target=worker_thread, args=("worker-%d" % (i + 1), args, deadline))
               for i in range(args.workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    stop_flag.set()
    time.sleep(args.supervise + 0.5)

    text = supervisor.digest()
    state = q.snapshot()["tasks"]
    print("\n== النتيجة ==")
    for tid in sorted(state):
        t = state[tid]
        print("%s  %-9s محاولات %d  %s" % (tid, t["state"], t["attempts"], t["note"]))
    log.ev("loop", "-", "END", "؛ ".join("%s=%d" % (k, sum(1 for t in state.values()
          if t["state"] == k)) for k in ("done", "stopped", "waiting")))
    print("\nالدايجست: logs/digest.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
