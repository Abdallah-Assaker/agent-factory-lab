# The worker's brain: this is where code actually gets written. Scripted today, a real model is one line away.
"""One contract for both: PROPOSER(spec, worktree) returns {path: content}, and content None means delete the file.

scripted_propose: builds the code from the task spec. No model, no key, no network.
llm_propose:      sends the same task to a real model and takes the files back.

The two lines at the bottom are the switch: put one in place of the other.
"""
import json
import os
import urllib.request

SYSTEM = """You are a coding worker in a factory. You get one task and the repo files.
Reply with JSON only: {"files": {"<path>": "<full new file content>"}}.
Use null as content to delete a file. Touch nothing outside the paths you were given."""


def scripted_propose(spec, worktree):
    """A scripted worker: generates code from the spec. No model, no money, no network."""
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
            raise SystemExit("the text to replace is not in %s" % s["path"])
        return {s["path"]: src.replace(s["old"], s["new"], 1)}
    if kind == "delete":
        return {s["path"]: None}
    raise SystemExit("unknown spec kind: %s" % kind)


def llm_propose(spec, worktree):
    """The real worker. Same contract: returns {path: content}."""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        raise SystemExit("set DEEPSEEK_API_KEY first")
    files = {}
    for root, _, names in os.walk(worktree):
        if ".git" in root:
            continue
        for n in names:
            p = os.path.join(root, n)
            if p.endswith(".py"):
                files[os.path.relpath(p, worktree)] = open(p, encoding="utf-8").read()
    prompt = "Task: %s\n\nFiles:\n%s" % (spec["title"], json.dumps(files, ensure_ascii=False))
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
# PROPOSER = llm_propose      # <- swap this line to run a real model
