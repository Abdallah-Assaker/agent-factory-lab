# 01 · العامل

**دور الملف:** `worker.py` ياخد مهمة، يعمل worktree لوحده، يكتب الملفات، ويعمل commit. مش بيحكم على شغله ومش بيمرج.

```mermaid
flowchart LR
    Q[tasks.json] --> C[claim<br/>حجز 25 ثانية]
    C --> W[git worktree<br/>runs/T1-worker-1]
    W --> P[propose.py<br/>يكتب الملفات]
    P --> K[git commit]
    K --> R[in_review]
```

**السطر اللي بيتغيّر لو حبيت موديل حقيقي** (آخر `propose.py`):

```python
PROPOSER = scripted_propose
# PROPOSER = llm_propose      # ← بدّل السطر ده
```

`llm_propose` جاهز بنفس العقد: بياخد المهمة والملفات، وبيرجّع `{مسار: محتوى}` من DeepSeek. المفتاح من `DEEPSEEK_API_KEY`.
