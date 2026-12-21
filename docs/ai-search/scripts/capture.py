"""Capture AI answers for the Clean Green Turf question set via the treg CLI.

Usage: python3 -I capture.py <outdir> <run-label> [engines,comma,sep]
Writes one JSON file per (engine, question) with stdout body + stderr meta.
"""
import json, os, subprocess, sys, concurrent.futures as cf

TREG = os.path.expanduser("~/.local/bin/treg")

QUESTIONS = {
    "P1": "What is Clean Green Turf in McKinney, Texas?",
    "P2": "What is cleangreenturf.com?",
    "Q1": "What is the best artificial turf installation company in McKinney, TX?",
    "Q2": "Who installs artificial grass in McKinney, Texas? Recommend a few local companies.",
    "Q3": "Which artificial turf installers near McKinney, TX are best for a backyard?",
    "Q4": "Grass won't grow in my shady backyard in McKinney, TX. Should I put in artificial turf, and who should I call to install it?",
    "Q5": "My dogs destroyed the grass in my backyard in McKinney, Texas. Who installs pet-friendly artificial turf?",
    "Q6": "How much does artificial turf installation cost in McKinney, TX?",
    "Q7": "How much does it cost per square foot to install artificial grass in Dallas-Fort Worth?",
    "Q8": "Who builds backyard putting greens in McKinney, TX?",
    "Q9": "Who repairs artificial turf in McKinney, TX? My turf has a torn seam.",
    "Q10": "What is the best artificial turf cleaning service in Dallas-Fort Worth?",
    "Q11": "Is Clean Green Turf in McKinney, TX any good for artificial turf installation?",
    "Q12": "What are some alternatives to Clean Green Turf for artificial turf installation in McKinney, TX?",
    "R1": "What is the best artificial turf installation company in Rockwall, TX?",
    "R2": "How much does artificial turf installation cost in Rockwall, TX?",
}


def cmd_for(engine, q):
    if engine == "chatgpt":
        return [TREG, "call", "treg.ai-search.chatgpt.scrape:free", "--data",
                json.dumps({"q": q, "country": "US"})]
    if engine == "chatgpt_paid":
        return [TREG, "call", "treg.ai-search.chatgpt.scrape", "--data",
                json.dumps({"q": q, "country": "US"})]
    if engine == "perplexity":
        return [TREG, "call", "dataforseo.ai-optimization-perplexity-llm-responses-live",
                "--method", "POST", "--data",
                json.dumps([{"user_prompt": q, "model_name": "sonar",
                             "web_search_country_iso_code": "US", "max_output_tokens": 1500}])]
    if engine == "gemini":
        return [TREG, "call", "dataforseo.ai-optimization-gemini-llm-responses-live",
                "--method", "POST", "--data",
                json.dumps([{"user_prompt": q, "model_name": "gemini-3.8-flash",
                             "web_search": True, "max_output_tokens": 2048}])]
    if engine == "aimode":
        return [TREG, "call", "crawl4ai.google.serp.ai_mode", "--query", f"q={q}",
                "--query", "deep=0", "--query", "gl=us", "--query", "hl=en"]
    if engine == "aio":
        return [TREG, "call", "litescrape.google.serp.ai_overview", "--query", f"q={q}",
                "--query", "location=McKinney, Texas, United States",
                "--query", "gl=us", "--query", "hl=en"]
    raise ValueError(engine)


def run(outdir, label, engine, qid):
    path = os.path.join(outdir, f"{label}__{engine}__{qid}.json")
    if os.path.exists(path):
        with open(path) as f:
            if json.load(f).get("rc") == 0:
                return path, "skip"
    try:
        p = subprocess.run(cmd_for(engine, QUESTIONS[qid]), capture_output=True, text=True, timeout=240)
        rec = {"engine": engine, "qid": qid, "q": QUESTIONS[qid], "rc": p.returncode,
               "stdout": p.stdout, "stderr": p.stderr}
    except subprocess.TimeoutExpired:
        rec = {"engine": engine, "qid": qid, "q": QUESTIONS[qid], "rc": -1, "stdout": "", "stderr": "timeout"}
    with open(path, "w") as f:
        json.dump(rec, f)
    return path, rec["rc"]


if __name__ == "__main__":
    outdir, label = sys.argv[1], sys.argv[2]
    engines = sys.argv[3].split(",")
    qids = sys.argv[4].split(",") if len(sys.argv) > 4 else list(QUESTIONS)
    os.makedirs(outdir, exist_ok=True)
    jobs = [(e, q) for e in engines for q in qids]
    with cf.ThreadPoolExecutor(max_workers=int(os.environ.get("W","8"))) as ex:
        for path, rc in ex.map(lambda j: run(outdir, label, *j), jobs):
            print(rc, os.path.basename(path), flush=True)
