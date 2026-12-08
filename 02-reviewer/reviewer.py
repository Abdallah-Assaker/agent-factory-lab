# المراجع: بيقرا الفرق بس، مبيعدّلش حاجة، وقولته يا yes يا no.
"""المراجع: بيقرا بس. مبيعدّلش ملف، ومش بيمرج. قولته ya yes ya no."""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
import log  # noqa: E402
import queue as q  # noqa: E402

TOY = os.path.join(ROOT, "runs", "toy")

# المسموح للعامل يلمسه
ALLOWED = ("calc.py", "ops/")
# ممنوع تماماً: لو لمسه، الشغل بيقف
FORBIDDEN = ("tests/", "build.sh", ".github/")


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=TOY, capture_output=True,
                          text=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    a = ap.parse_args()
    t = q.snapshot()["tasks"][a.task]
    sha, branch = t["sha"], t["branch"]
    base = git("merge-base", "main", sha)
    rows = [r.split("\t") for r in git("diff", "--name-status", base, sha).splitlines() if r]
    diff = git("diff", base, sha)
    added = sum(1 for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    commits = int(git("rev-list", "--count", "%s..%s" % (base, sha)) or 0)

    reasons = []
    if not rows:
        reasons.append("مفيش تغيير في الديف")
    for row in rows:
        st, path = row[0], row[-1]
        if st == "D":
            reasons.append("مسح ملف: " + path)
        if path.startswith(FORBIDDEN):
            reasons.append("لمس ملف ممنوع: " + path)
        elif not path.startswith(ALLOWED):
            reasons.append("ملف بره المسموح: " + path)
    if added > 80:
        reasons.append("تغيير كبير: %d سطر" % added)
    if commits > 1:
        reasons.append("%d كوميتات بدل واحد" % commits)

    verdict = "no" if reasons else "yes"
    out = {"task": a.task, "verdict": verdict, "reasons": reasons,
           "files": ["%s %s" % (r[0], r[-1]) for r in rows], "added_lines": added,
           "sha": sha}
    os.makedirs(os.path.join(ROOT, "runs", "review"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "runs", "review", a.task + ".json"), "w"),
              ensure_ascii=False)
    log.ev("reviewer", a.task, "REVIEW", "%s | %s" % (verdict, "; ".join(reasons) or "سليم"))
    print(json.dumps(out, ensure_ascii=False))
    return 0 if verdict == "yes" else 1


if __name__ == "__main__":
    sys.exit(main())
