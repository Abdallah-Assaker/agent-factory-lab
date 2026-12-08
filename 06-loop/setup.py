# التجهيز: ينسخ الريبو التجريبي ويعمل له git جديد، ويفضّي الطابور واللوج.
"""تجهيز من الأول: ينسخ الريبو التجريبي من 07-toy ويعمل له git جديد، ويفضّي الطابور واللوج."""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "00-queue"))
import queue as q  # noqa: E402

SEED_TOY = os.path.join(ROOT, "07-toy")
TOY = os.path.join(ROOT, "runs", "toy")


def git(*args):
    r = subprocess.run(["git"] + list(args), cwd=TOY, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("git %s: %s" % (" ".join(args), r.stderr))
    return r.stdout


def main():
    for d in ("runs", "logs"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    shutil.copytree(SEED_TOY, TOY, ignore=shutil.ignore_patterns("README.md", "__pycache__", ".git"))
    os.chmod(os.path.join(TOY, "build.sh"), 0o755)
    git("init", "-q", "-b", "main")
    git("config", "user.name", "factory")
    git("config", "user.email", "factory@local")
    git("add", "-A")
    git("commit", "-q", "-m", "07-toy: البداية")
    q.init()
    print("READY  toy @", git("rev-parse", "--short", "HEAD").strip(),
          "| مهام:", len(q.specs()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
