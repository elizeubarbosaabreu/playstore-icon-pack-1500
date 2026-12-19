#!/usr/bin/env python3
"""Combina o pool da busca com os detalhes exatos (nome/gênero/downloads) e gera apps_final.json."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(f"{HERE}/data/apps_raw.json", encoding="utf-8"))
det = json.load(open(f"{HERE}/data/details.json", encoding="utf-8"))
CANON_PATH = f"{HERE}/build.py"

def fmt_installs(n):
    if n >= 1_000_000_000:
        v = n / 1_000_000_000
        s = f"{v:.1f}".replace(".0", "").replace(".", ",")
        return f"{s} bi+"
    if n >= 1_000_000:
        v = n / 1_000_000
        s = f"{v:.1f}".replace(".0", "").replace(".", ",")
        return f"{s} mi+"
    if n >= 1_000:
        return f"{n // 1000} mil+"
    return f"{n}+"

out = []
for a in raw:
    d = det.get(a["appId"])
    if not d or not d.get("realInstalls"):
        continue
    out.append({
        "appId": a["appId"],
        "name": d["title"],
        "genre": d["genre"],
        "installs": d["realInstalls"],
        "installsText": fmt_installs(d["realInstalls"]),
        "developer": d.get("developer") or "",
    })
out.sort(key=lambda x: (-x["installs"], x["appId"]))
json.dump(out, open(f"{HERE}/data/apps_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} apps com detalhes; top 5:")
for x in out[:5]:
    print(f"  {x['installs']:>14,}  {x['name'][:30]:<30} {x['genre']}")
print("corte 1500:", out[1499]["name"], out[1499]["installs"], out[1499]["genre"])
