#!/usr/bin/env python3
"""
Evidence-first research agent for the Composio AI Product Ops take-home.

Core design:
1. Read the 100-app seed CSV.
2. Fetch the provider's hinted documentation URL.
3. Extract a compact text snapshot and rule-based evidence signals.
4. Keep the original row + evidence metadata; never overwrite provider claims silently.
5. Emit confidence + human-review flags.
6. Optional Composio SDK/MCP probe lives in composio_probe.py.

This is intentionally deterministic at the extraction layer: it is easier to audit
than an LLM that invents a confident answer from weak evidence.
"""

import argparse, csv, json, re, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from html import unescape

UA = "Composio-AI-Product-Ops-Research/1.0"

PATTERNS = {
    "oauth": r"\boauth(?:\s*2(?:\.0)?)?\b|\bopenid\b",
    "api_key": r"\bapi\s*key\b|\baccess token\b|\bbearer\b|\bpersonal access token\b",
    "basic": r"\bbasic auth(?:entication)?\b",
    "review": r"\b(?:review|approval|approve|application review|access level)\b",
    "admin": r"\badmin(?:istrator)?\b|\bworkspace owner\b",
    "paid": r"\b(?:paid|pricing|plan|subscription)\b",
    "partner": r"\bpartner(?:ship)?\b|\bcontact sales\b",
    "mcp": r"\bmodel context protocol\b|\bmcp\b",
    "graphql": r"\bgraphql\b",
    "rest": r"\brest(?:ful)?\b|\bapi reference\b",
}

def fetch(url, timeout=20):
    req = Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    with urlopen(req, timeout=timeout) as r:
        raw = r.read(400_000)
        return raw.decode("utf-8", errors="ignore"), getattr(r, "status", 200), r.geturl()

def clean_html(raw):
    raw = re.sub(r"<script[\s\S]*?</script>", " ", raw, flags=re.I)
    raw = re.sub(r"<style[\s\S]*?</style>", " ", raw, flags=re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = unescape(raw)
    return re.sub(r"\s+", " ", raw).strip()

def extract_signals(text):
    t = text.lower()
    hits = {k: bool(re.search(p, t)) for k,p in PATTERNS.items()}
    snippets = {}
    for k,p in PATTERNS.items():
        m = re.search(p, t)
        if m:
            snippets[k] = t[max(0,m.start()-140):m.end()+220]
    return hits, snippets

def research(row):
    url = row["evidence_url"]
    result = dict(row)
    result["retrieval_status"] = "not_attempted"
    result["retrieved_url"] = url
    result["evidence_signals"] = {}
    result["evidence_snippets"] = {}
    result["review_flags"] = []
    try:
        raw, status, final_url = fetch(url)
        text = clean_html(raw)
        hits, snippets = extract_signals(text)
        result["retrieval_status"] = f"ok:{status}"
        result["retrieved_url"] = final_url
        result["evidence_signals"] = hits
        result["evidence_snippets"] = snippets
        # Evidence-first review queue: anything involving access friction or MCP
        if hits["review"] or hits["admin"] or hits["paid"] or hits["partner"]:
            result["review_flags"].append("access_claim")
        if hits["mcp"]:
            result["review_flags"].append("mcp_claim")
        result["confidence"] = "high" if sum(hits.values()) >= 2 else "medium"
    except Exception as e:
        result["retrieval_status"] = "error"
        result["error"] = str(e)
        result["confidence"] = "low"
        result["review_flags"].append("retrieval_failed")
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="research_set.csv")
    ap.add_argument("--out", default="results.json")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    with open(args.input, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = [None] * len(rows)
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(research, row): i for i,row in enumerate(rows)}
        for fut in as_completed(futures):
            results[futures[fut]] = fut.result()

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"researched={len(results)} output={args.out}")

if __name__ == "__main__":
    main()
