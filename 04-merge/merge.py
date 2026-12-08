# الدمج: بيرفض يشتغل إلا لو البوابة خضراء والمراجع قال yes على نفس الـ commit.
"""الدمج: بيرفض يشتغل إلا لو البوابة خضراء والمراجع قال yes على نفس الـ sha."""
import argparse
import fcntl
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
import log  # noqa: E402
import queue as q  # noqa: E402

TOY = os.path.join(ROOT, "runs", "toy")
RUNS = os.path.join(ROOT, "runs")


def git(*args):
    r = subprocess.run(["git"] + list(args), cwd=TOY, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("git %s فشل: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    a = ap.parse_args()
    t = q.snapshot()["tasks"][a.task]

    rev = json.load(open(os.path.join(RUNS, "review", a.task + ".json"), encoding="utf-8"))
    gate = json.load(open(os.path.join(RUNS, "gate", a.task + ".json"), encoding="utf-8"))
    if rev["verdict"] != "yes":
        log.ev("merge", a.task, "REFUSE", "المراجع قال no")
        return 1
    if not gate["green"]:
        log.ev("merge", a.task, "REFUSE", "البوابة حمراء")
        return 1
    if gate["sha"] != t["sha"]:
        log.ev("merge", a.task, "REFUSE", "البوابة جرّبت sha تاني، الموافقة لاغية")
        return 1

    os.makedirs(RUNS, exist_ok=True)
    with open(os.path.join(RUNS, ".merge.lock"), "a+") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)  # دمج واحد في المرة، مش اتنين على نفس الريبو
        git("checkout", "-q", "main")
        git("merge", "--no-ff", "-q", t["branch"], "-m",
            "merge %s (gate green %s, review yes)" % (a.task, gate["ts"]))
        head = git("rev-parse", "--short", "HEAD")
        fcntl.flock(lk, fcntl.LOCK_UN)

    q.update(a.task, state="done", done_at=log.time.strftime("%Y-%m-%d %H:%M:%S"),
             gate="green", review="yes")
    for d in (os.path.join(RUNS, "%s-%s" % (a.task, t["owner"])), os.path.join(RUNS, "gate-" + a.task)):
        subprocess.run(["git", "worktree", "remove", "--force", d], cwd=TOY, capture_output=True)
        shutil.rmtree(d, ignore_errors=True)
    log.ev("merge", a.task, "MERGED", "main @ %s" % head)
    return 0


if __name__ == "__main__":
    sys.exit(main())
