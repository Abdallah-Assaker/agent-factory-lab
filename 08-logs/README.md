# 08 · اللوج الحقيقي

**دور الملف:** دي اللوجات اللي طلعت من تشغيل حقيقي، منسوخة زي ما هي.

| ملف | إيه ده |
|---|---|
| `factory.jsonl` | كل حدث: `ts actor event task msg` |
| `digest.md` | الدايجست اللي كتبه المشرف في آخر اللفة |
| `escalations.md` | اللي وقف ومحتاج قرار |
| `gate/T1.json` | نتيجة البوابة: الخطوات، الـ rc، والـ sha |

```mermaid
flowchart LR
    L[factory.jsonl] --> G1[grep MERGED]
    L --> G2[grep REQUEUE]
    L --> G3[grep ESCALATE]
    L --> D[digest.md]
```

أهم أربع أوامر:

```bash
grep MERGED   logs/factory.jsonl
grep REQUEUE  logs/factory.jsonl
grep ESCALATE logs/factory.jsonl
grep GATE     logs/factory.jsonl
```
