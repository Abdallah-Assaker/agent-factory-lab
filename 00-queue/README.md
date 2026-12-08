# 00 · الطابور

**دور الملف:** `queue.py` بيحفظ كل مهمة في أنهي حالة، وبيحجزها لعامل واحد بوقت (lease)، والقفل بيمنع اتنين ياخدوا نفس المهمة.

```mermaid
stateDiagram-v2
    [*] --> waiting
    waiting --> claimed: claim(owner, lease)
    claimed --> in_review: العامل عمل commit
    claimed --> waiting: الحجز خلص والمشرف رجّعها
    in_review --> done: بوابة خضراء + دمج
    in_review --> stopped: المراجع رفض أو البوابة حمرا مرتين
```

| ملف | سطر |
|---|---|
| `queue.py` | الحالات، `claim`، `requeue_stale`، القفل `flock` والكتابة الذرية |
| `log.py` | كل حدث سطر JSON في `logs/factory.jsonl` + نفس السطر على الشاشة |
| `esc.py` | لما مهمة تقف، بتتكتب في `logs/escalations.md` |
| `tasks.json` | خمس مهام البداية (`spec` لكل واحدة) |
