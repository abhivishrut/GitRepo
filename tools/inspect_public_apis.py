from pathlib import Path
import re
p=Path(r"D:\Git1 Api\research-source\public-apis\README.md")
lines=p.read_text(encoding="utf-8-sig").splitlines()
category=None
entries=[]
categories={}
for line in lines:
    h=re.match(r"^###\s+(.+?)\s*$",line)
    if h:
        category=h.group(1).strip()
        categories.setdefault(category,0)
        continue
    if not category: continue
    if not line.lstrip().startswith("|"): continue
    cells=[x.strip() for x in line.strip().strip("|").split("|")]
    if len(cells)<5: continue
    if cells[0].lower()=="api" or set(cells[0]) <= set("-:"): continue
    m=re.search(r"\[([^\]]+)\]\((https?://[^)]+)\)",cells[0])
    if not m: continue
    name,url=m.groups()
    desc=cells[1] if len(cells)>1 else ""
    auth=cells[2] if len(cells)>2 else ""
    https=cells[3] if len(cells)>3 else ""
    cors=cells[4] if len(cells)>4 else ""
    if category in ("MCP Servers","APILayer APIs"): continue
    entries.append((category,name,url,desc,auth,https,cors))
    categories[category]=categories.get(category,0)+1
print("CATEGORIES",len(categories))
print("ENTRIES",len(entries))
for k,v in categories.items(): print(v,k)
valid=("No","apiKey","OAuth","User-Agent","X-Mashape-Key")
print("BAD_AUTH",[(x[1],x[4]) for x in entries if x[4].strip(" \u0060") not in valid][:50])
print("SAMPLE",entries[:3])
