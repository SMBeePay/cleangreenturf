"""Normalize captured answers to {key, engine, run, qid, ok, text, sources[]} JSONL."""
import json, glob, os, sys


def parse(rec):
    eng = rec["engine"]
    if rec["rc"] != 0:
        return False, "", []
    d = json.loads(rec["stdout"])
    if eng == "chatgpt":
        o = d.get("output") or {}
        srcs = [s.get("url") or s.get("link") for s in (o.get("sources") or []) if isinstance(s, dict)]
        return bool(o.get("answer")), o.get("markdown") or o.get("answer") or "", srcs
    if eng in ("perplexity", "gemini"):
        t = d["tasks"][0]
        if t.get("status_code") != 20000 or not t.get("result"):
            return False, "", []
        text, srcs = [], []
        for it in t["result"][0].get("items") or []:
            for s in it.get("sections") or []:
                text.append(s.get("text") or "")
                for a in s.get("annotations") or []:
                    if a.get("url"):
                        srcs.append(a["url"])
        return True, "\n".join(text), srcs
    if eng == "aio":
        a = d.get("ai_overview")
        if not a:
            return False, "", []
        parts = []
        def walk(b):
            if isinstance(b, dict):
                for k in ("snippet", "title"):
                    if isinstance(b.get(k), str):
                        parts.append(b[k])
                if "table" in b:
                    for row in b["table"]:
                        parts.append(" | ".join(row.get("cells", [])))
                for v in b.values():
                    if isinstance(v, (list, dict)):
                        walk(v)
            elif isinstance(b, list):
                for x in b:
                    walk(x)
        walk(a.get("text_blocks") or [])
        srcs = [r.get("link") for r in (a.get("references") or []) if r.get("link")]
        return True, "\n".join(parts), srcs
    return False, "", []


out = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    rec = json.load(open(f))
    run = os.path.basename(f).split("__")[0]
    try:
        ok, text, srcs = parse(rec)
    except Exception as e:  # malformed body = not observed
        ok, text, srcs = False, f"PARSE ERROR {e}", []
    out.append({"run": run, "engine": rec["engine"], "qid": rec["qid"], "q": rec["q"],
                "ok": ok, "text": text, "sources": srcs})
with open(sys.argv[2], "w") as fh:
    for o in out:
        fh.write(json.dumps(o) + "\n")
print(len(out), "records,", sum(o["ok"] for o in out), "observed")
