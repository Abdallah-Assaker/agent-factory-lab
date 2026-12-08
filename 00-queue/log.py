# السجل: كل حدث بيتكتب سطر JSON في logs/factory.jsonl، ونفسه بيطبع على الشاشة.
"""سجل واحد لكل حاجة بتحصل: JSONL للقراءة بالبرامج، وسطر مقروء على الشاشة."""
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGDIR = os.path.join(ROOT, "logs")
LOG = os.path.join(LOGDIR, "factory.jsonl")


def ev(actor, task, event, msg=""):
    os.makedirs(LOGDIR, exist_ok=True)
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "epoch": int(time.time()),
           "actor": actor, "task": task or "-", "event": event, "msg": msg}
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("%s %-10s %-11s %-3s %s" % (time.strftime("%H:%M:%S"), actor, event,
                                      task or "-", msg), flush=True)


def tail(n=40):
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding="utf-8") as f:
        return [json.loads(x) for x in f.readlines()[-n:]]
