# الوقفات: أي مهمة بتقف بتتكتب في logs/escalations.md عشان تتقرا الصبح.
"""لما مهمة تقف، بتتسجل هنا. ده الملف اللي بيتقرأ الصبح."""
import os
import time

import log

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "logs", "escalations.md")


def stop(tid, title, reason):
    os.makedirs(os.path.dirname(F), exist_ok=True)
    new = not os.path.exists(F)
    with open(F, "a", encoding="utf-8") as f:
        if new:
            f.write("# وقف ومحتاج قرارك\n\n")
        f.write("- **%s** %s\n  - السبب: %s\n  - الوقت: %s\n"
                % (tid, title, reason, time.strftime("%Y-%m-%d %H:%M:%S")))
    log.ev("system", tid, "ESCALATE", reason)
