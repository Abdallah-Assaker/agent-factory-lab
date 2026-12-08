# مخ العامل: هنا بيتكتب الكود فعلاً. سكريبت دلوقتي، وموديل حقيقي بسطر واحد.
"""عقد واحد للاتنين: PROPOSER(spec, worktree) بيرجّع {مسار: محتوى}، والمحتوى None معناه امسح الملف.

scripted_propose: بيولّد الكود من spec، من غير موديل (ده اللي شغال الليلة).
llm_propose:      بيبعت نفس المهمة لموديل حقيقي ويرجّع منه الملفات.

السطرين اللي تحت هما المفتاح: بدّل واحد مكان التاني وخلاص.
"""
import json
import os
import urllib.request

SYSTEM = """You are a coding worker in a factory. You get one task and the repo files.
Reply with JSON only: {"files": {"<path>": "<full new file content>"}}.
Use null as content to delete a file. Touch nothing outside the paths you were given."""


def scripted_propose(spec, worktree):
    """عامل مكتوب بالسكريبت: بيولّد كود من spec. مفيش موديل، مفيش فلوس، مفيش نت."""
    s = spec["spec"]
    kind = s["kind"]
    if kind == "module":
        head = ('"""%s"""\n\n\n' % s["doc"]) if s.get("doc") else ""
        return {s["path"]: head + "def %s(%s):\n    %s\n" % (s["name"], s["params"], s["expr"])}
    if kind == "replace":
        full = os.path.join(worktree, s["path"])
        with open(full, encoding="utf-8") as f:
            src = f.read()
        if s["old"] not in src:
            raise SystemExit("النص المطلوب تغييره مش موجود في %s" % s["path"])
        return {s["path"]: src.replace(s["old"], s["new"], 1)}
    if kind == "delete":
        return {s["path"]: None}
    raise SystemExit("spec مش معروف: %s" % kind)


def llm_propose(spec, worktree):
    """العامل الحقيقي. نفس العقد بالظبط: بيرجّع {path: content}."""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        raise SystemExit("حط DEEPSEEK_API_KEY الأول")
    files = {}
    for root, _, names in os.walk(worktree):
        if ".git" in root:
            continue
        for n in names:
            p = os.path.join(root, n)
            if p.endswith(".py"):
                files[os.path.relpath(p, worktree)] = open(p, encoding="utf-8").read()
    prompt = "المهمة: %s\n\nالملفات:\n%s" % (spec["title"], json.dumps(files, ensure_ascii=False))
    body = {"model": "deepseek-chat", "temperature": 0,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt}]}
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    out = json.loads(urllib.request.urlopen(req, timeout=180).read().decode("utf-8"))
    return json.loads(out["choices"][0]["message"]["content"])["files"]


PROPOSER = scripted_propose
# PROPOSER = llm_propose      # ← بدّل السطر ده عشان تشغّل موديل حقيقي
