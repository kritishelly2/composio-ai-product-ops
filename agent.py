#!/usr/bin/env python3
import argparse,csv,json,re,time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen

PATTERNS={
"OAuth2":r"\boauth(?:2| 2\.0)?\b|authorization code|client credentials",
"API key":r"\bapi key\b|api-key|developer token|private key",
"Token":r"\baccess token\b|\bbearer\b|personal access token|\bpat\b",
"Basic":r"basic authentication|http basic",
"MCP":r"\bMCP\b|Model Context Protocol|mcp server",
"Gate":r"admin|approval|review|partner|contact sales|enterprise|paid plan|production access|verification"}

def fetch(url):
    req=Request(url,headers={"User-Agent":"Composio-Product-Ops-Research-Agent/1.1"})
    with urlopen(req,timeout=20) as r:return re.sub(r"\s+"," ",r.read().decode("utf-8","ignore"))

def snippets(text,pat):
    out=[]
    for m in re.finditer(pat,text,re.I):
        out.append(text[max(0,m.start()-180):min(len(text),m.end()+300)])
        if len(out)>=3:break
    return out

def research(row):
    out=dict(row);out["evidence"]={}
    try:text=fetch(row["evidence_url"])
    except Exception as e:
        out["fetch_error"]=str(e);out["confidence"]="low";out["needs_human_review"]=True;return out
    for k,p in PATTERNS.items():out["evidence"][k]=snippets(text,p)
    score=sum(bool(v) for v in out["evidence"].values())
    out["confidence"]="high" if score>=3 else ("medium" if score else "low")
    out["needs_human_review"]=out["confidence"]!="high"
    return out

p=argparse.ArgumentParser();p.add_argument("--input",default="research_set.csv");p.add_argument("--out",default="results.json");a=p.parse_args()
with open(a.input,encoding="utf8") as f:rows=list(csv.DictReader(f))
with ThreadPoolExecutor(max_workers=8) as ex:results=list(ex.map(research,rows))
with open(a.out,"w",encoding="utf8") as f:json.dump({"generated_at":time.strftime("%Y-%m-%dT%H:%M:%SZ"),"count":len(results),"results":results},f,indent=2,ensure_ascii=False)
print(f"Researched {len(results)} apps; human-review queue: {sum(x['needs_human_review'] for x in results)}")
