from pathlib import Path
from urllib.request import Request,urlopen
import json,sys
ROOT=Path(__file__).resolve().parents[1]; urls=set()
for p in ROOT.rglob("*.json"):
    if "backups" in p.parts: continue
    try: obj=json.loads(p.read_text(encoding="utf-8"))
    except Exception: continue
    def walk(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k.lower() in ("url","repositoryurl","officialwebsite","documentationurl","sourceurl") and isinstance(v,str) and v.startswith("http"): urls.add(v)
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(obj)
failed=[]
for url in sorted(urls):
    try:
        req=Request(url,headers={"User-Agent":"Git1API-Link-Checker/1.0"},method="HEAD")
        with urlopen(req,timeout=12) as r: print(r.status,url)
    except Exception as e:
        failed.append((url,str(e))); print("CHECK",url,str(e))
print(f"Checked {len(urls)} unique URLs; {len(failed)} need manual review.")
sys.exit(1 if failed else 0)
