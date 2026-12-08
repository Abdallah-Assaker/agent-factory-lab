# The worker: takes one task, works in its own worktree, commits, and hands it over. It does not judge or merge.
"""One worker: claim a task, work in a separate git worktree, write the files, make one commit.

It never runs the tests and never merges. Handing over is the end of its job.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "01-queue"))
import log  # noqa: E402
import propose  # noqa: E402
import queue as q  # noqa: E402

TOY = os.path.join(ROOT, "runs", "toy")
RUNS = os.path.join(ROOT, "runs")


def git(*args, cwd=TOY, check=True):
    r = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit("git %s failed:\n%s%s" % (" ".join(args), r.stdout, r.stderr))
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--lease", type=int, default=25)
    ap.add_argument("--crash", default="", help="die while holding this task (simulated failure)")
    ap.add_argument("--result-file", required=True)
    a = ap.parse_args()

    task = q.claim(a.name, a.lease)
    if not task:
        json.dump({"task": None}, open(a.result_file, "w"))
        return 3

    tid = task["id"]
    json.dump({"task": tid}, open(a.result_file, "w"))
    log.ev(a.name, tid, "CLAIM", "attempt %d, lease %ds" % (task["attempts"], a.lease))

    if a.crash == tid and task["attempts"] == 1:
        log.ev(a.name, tid, "CRASH", "worker died holding the claim (simulated)")
        os._exit(9)

    branch = "task/" + tid
    wt = os.path.join(RUNS, "%s-%s" % (tid, a.name))
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=TOY,
                   capture_output=True, text=True)
    shutil.rmtree(wt, ignore_errors=True)
    git("worktree", "prune")
    git("branch", "-D", branch, check=False)
    git("worktree", "add", "-f", wt, "-b", branch, "main")
    log.ev(a.name, tid, "WORKTREE", os.path.relpath(wt, ROOT))

    spec = q.specs()[tid]
    files = propose.PROPOSER(spec, wt)
    for path, content in files.items():
        full = os.path.join(wt, path)
        if content is None:
            os.remove(full)
            log.ev(a.name, tid, "DELETE", path)
            continue
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        log.ev(a.name, tid, "WRITE", "%s (%d bytes)" % (path, len(content)))

    git("add", "-A", cwd=wt)
    if not git("status", "--porcelain", cwd=wt):
        q.update(tid, state="stopped", note="worker found nothing to change, looks already done")
        log.ev(a.name, tid, "NOCHANGE", "no change, stopped for review")
        return 4
    git("-c", "user.name=" + a.name, "-c", "user.email=%s@factory.local" % a.name,
        "commit", "-q", "-m", "%s: %s" % (tid, task["title"]), cwd=wt)
    sha = git("rev-parse", "HEAD", cwd=wt)
    stat = git("show", "--stat", "--oneline", "HEAD", cwd=wt)
    q.update(tid, state="in_review", branch=branch, sha=sha, owner=a.name)
    json.dump({"task": tid, "sha": sha, "branch": branch}, open(a.result_file, "w"))
    log.ev(a.name, tid, "COMMIT", "%s | %s" % (sha[:8], stat.splitlines()[-1].strip()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
