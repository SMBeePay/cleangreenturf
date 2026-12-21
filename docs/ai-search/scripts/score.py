import json, re, collections, sys
from urllib.parse import urlparse

ENT = {
    "Clean Green Turf": (r"clean green turf", "cleangreenturf.com"),
    "DFW Turf Pros": (r"dfw turf pros", "dfwturfpros.net"),
    "Grounds Guys": (r"grounds guys", "groundsguys.com"),
    "Fairway Turf": (r"fairway turf", "fairway-turf.com"),
    "Texas Tuff": (r"texas tuff", "texas-tuff.com"),
    "TurfRocks": (r"turf ?rocks", "turfrocks.com"),
    "Total Turf Works": (r"total turf works", "totalturfworks.net"),
    "WinterGreen": (r"wintergreen", "wintergreengrass.com"),
    "Big Bully Turf": (r"big bully", "bigbullyturf.com"),
    "Two Sons": (r"two sons", "twosonsfencing.com"),
    "Lone Star Turf": (r"lone star turf", "lsturf.com"),
    "Green Forever": (r"green forever", "greenforever"),
    "Texas Turf Pros": (r"texas turf pros", "texasturfpros"),
    "Fletcher Outdoor": (r"fletcher outdoor", "fletcher"),
}
KIND = {"Q1": "Category", "Q2": "Category", "Q3": "Category", "Q8": "Category", "R1": "Category",
        "Q4": "Problem", "Q5": "Problem", "Q9": "Repair", "Q6": "Cost", "Q7": "Cost", "R2": "Cost",
        "Q10": "Cleaning", "Q11": "Brand", "Q12": "Brand"}

rows = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in rows if r["qid"] in KIND and r["ok"]]


def state(r, ent):
    rx, dom = ENT[ent]
    doms = " ".join(urlparse(u).netloc for u in r["sources"] if u).lower()
    named = re.search(rx, r["text"], re.I)
    if dom in doms or (dom in r["text"].lower() and named):
        return "C"
    return "M" if named else "A"


def share(rs, ent):
    if not rs:
        return None
    v = sum({"C": 1, "M": .5, "A": 0}[state(r, ent)] for r in rs)
    named = sum(state(r, ent) != "A" for r in rs)
    return v / len(rs), named, len(rs)


print("observed answers:", len(rows))
tab = []
for e in ENT:
    s, n, d = share(rows, e)
    tab.append((s, e, n, d))
for s, e, n, d in sorted(tab, reverse=True):
    line = f"{e:18} share {s:4.0%}  named {n}/{d}"
    for k in ["Category", "Problem", "Repair", "Cost", "Cleaning", "Brand"]:
        rs = [r for r in rows if KIND[r["qid"]] == k]
        ss = share(rs, e)
        line += f" | {k[:5]} {ss[1]}/{ss[2]}"
    for eng in ["chatgpt", "perplexity", "gemini", "aio"]:
        rs = [r for r in rows if r["engine"] == eng and KIND[r["qid"]] != "Brand"]
        ss = share(rs, e)
        line += f" | {eng[:4]} {ss[1]}/{ss[2]}"
    print(line)

print()
print("per question, Clean Green Turf state by engine/run:")
by = collections.defaultdict(list)
for r in rows:
    by[r["qid"]].append(f"{r['engine'][:4]}{r['run'][-1]}:{state(r, 'Clean Green Turf')}")
for q in KIND:
    print(q, KIND[q], " ".join(sorted(by[q])))
print()
print("empty answers (no business named):")
for r in rows:
    if not any(state(r, e) != "A" for e in ENT) and KIND[r["qid"]] not in ("Brand",):
        print(" ", r["run"], r["engine"], r["qid"])
