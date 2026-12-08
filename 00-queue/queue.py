# الطابور: حالات المهمة، والحجز بوقت، والقفل اللي بيمنع عاملين ياخدوا نفس المهمة.
"""الطابور: الحالات، والقفل، والـ lease.

الحالات: waiting → claimed → in_review → done / stopped
القفل (flock) هو اللي بيمنع عاملين ياخدوا نفس المهمة في نفس اللحظة.
"""
import fcntl
import json
import os
import time
from contextlib import contextmanager

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QDIR = os.path.join(ROOT, "queue")
STATE = os.path.join(QDIR, "state.json")
SEED = os.path.join(ROOT, "00-queue", "tasks.json")
LOCKF = os.path.join(QDIR, ".lock")


@contextmanager
def lock():
    os.makedirs(QDIR, exist_ok=True)
    f = open(LOCKF, "a+")
    try:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(f, fcntl.LOCK_UN)
        f.close()


def read():
    with open(STATE, encoding="utf-8") as f:
        return json.load(f)


def write(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, STATE)  # كتابة ذرية: الملف يا قديم يا جديد، مفيش نص-نص


def specs():
    with open(SEED, encoding="utf-8") as f:
        return {t["id"]: t for t in json.load(f)["tasks"]}


def init():
    state = {"created": int(time.time()), "tasks": {}}
    for tid, s in specs().items():
        state["tasks"][tid] = {
            "id": tid, "title": s["title"], "state": "waiting",
            "owner": None, "lease_until": None, "attempts": 0,
            "branch": None, "sha": None, "review": None, "gate": None,
            "note": "", "done_at": None,
        }
    with lock():
        write(state)
    return state


def claim(owner, lease_sec):
    """ياخد أول مهمة waiting ويحجزها. الحجز له وقت، بعديه ترجع للطابور."""
    now = int(time.time())
    with lock():
        state = read()
        for tid, t in state["tasks"].items():
            if t["state"] == "waiting" and t["attempts"] < 3:
                t.update(state="claimed", owner=owner, lease_until=now + lease_sec,
                         attempts=t["attempts"] + 1, note="")
                write(state)
                return dict(t)
    return None


def update(tid, **fields):
    with lock():
        state = read()
        state["tasks"][tid].update(fields)
        write(state)
        return dict(state["tasks"][tid])


def requeue_stale(now=None):
    """أي مهمة claimed وخلص وقت حجزها ترجع waiting. ده اللي بيمنع الشغل يعلّق للأبد."""
    now = now or int(time.time())
    out = []
    with lock():
        state = read()
        for tid, t in state["tasks"].items():
            if t["state"] == "claimed" and (t["lease_until"] or 0) < now:
                t.update(state="waiting", owner=None, lease_until=None,
                         note="lease expired, requeued by supervisor")
                out.append(dict(t))
        if out:
            write(state)
    return out


def snapshot():
    with lock():
        return read()
