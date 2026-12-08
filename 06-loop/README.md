# 06 · الحلقة

**دور الملف:** `loop.py` يوصّل الخطوات ببعض ويشغّل أكتر من عامل في نفس الوقت، و`setup.py` يجهّز من الأول.

```mermaid
flowchart LR
    W1[worker-1] --> P1[مراجع] --> G1[بوابة] --> M1[دمج]
    W2[worker-2] --> P2[مراجع] --> G2[بوابة] --> M2[دمج]
    SUP[المشرف<br/>كل 5 ثواني] -.-> Q[(الطابور)]
    W1 -.-> Q
    W2 -.-> Q
    M1 --> MAIN[(main)]
    M2 --> MAIN
```

```bash
bash 06-loop/start.sh 30      # يجهّز ويشغّل نص ساعة
python3 06-loop/status.py     # الطابور دلوقتي
cat logs/digest.md            # الدايجست
```
