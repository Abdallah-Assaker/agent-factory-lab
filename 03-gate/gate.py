# البوابة: بتشغّل البناء وتستات الريبو وتست القبول على نسخة نضيفة، وهي الوحيدة اللي بتوافق على دمج.
"""البوابة: بتشغّل البناء والتستات وتست القبول على نسخة نضيفة من الفرع.

مفيش حاجة تانية مسموح لها توافق على دمج. البوابة بتسجّل الـ sha اللي جرّبته،
عشان لو الفرع اتغيّر بعد كده، الموافقة تبقى لاغية.
"""
import argparse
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


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180)
    return {"cmd": " ".join(cmd), "rc": r.returncode,
            "out": (r.stdout + r.stderr).strip()[-600:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    a = ap.parse_args()
    t = q.snapshot()["tasks"][a.task]
    sha = t["sha"]
    wt = os.path.join(RUNS, "gate-" + a.task)
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=TOY,
                   capture_output=True, text=True)
    shutil.rmtree(wt, ignore_errors=True)
    subprocess.run(["git", "worktree", "prune"], cwd=TOY, capture_output=True)
    subprocess.run(["git", "worktree", "add", "-f", "--detach", wt, sha],
                   cwd=TOY, check=True, capture_output=True, text=True)

    acc_src = os.path.join(ROOT, "03-gate", "acceptance", a.task + ".py")
    acc = "_acc_" + a.task
    if os.path.exists(acc_src):
        shutil.copy(acc_src, os.path.join(wt, acc + ".py"))

    steps = [run(["bash", "build.sh"], wt),
             run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], wt)]
    if os.path.exists(acc_src):
        steps.append(run([sys.executable, "-m", "unittest", acc], wt))

    green = all(s["rc"] == 0 for s in steps)
    out = {"task": a.task, "sha": sha, "green": green,
           "steps": steps, "ts": log.time.strftime("%Y-%m-%d %H:%M:%S")}
    os.makedirs(os.path.join(RUNS, "gate"), exist_ok=True)
    json.dump(out, open(os.path.join(RUNS, "gate", a.task + ".json"), "w"),
              ensure_ascii=False, indent=2)
    log.ev("gate", a.task, "GATE", "green" if green else "RED | " + " | ".join(
        "%s rc=%d" % (s["cmd"].split()[0], s["rc"]) for s in steps if s["rc"] != 0))
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=TOY,
                   capture_output=True, text=True)
    print(json.dumps({"task": a.task, "green": green}, ensure_ascii=False))
    return 0 if green else 1


if __name__ == "__main__":
    sys.exit(main())
