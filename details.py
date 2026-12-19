#!/usr/bin/env python3
"""Busca detalhes (nome em inglês, gênero, downloads exatos) dos principais candidatos."""
import json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from google_play_scraper import app as app_detail

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "details.json")
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 2500

apps = json.load(open(os.path.join(HERE, "data", "apps_raw.json"), encoding="utf-8"))
apps = [a for a in apps if a.get("appId")]
apps.sort(key=lambda a: (-a["installs"], a["appId"]))
apps = apps[:LIMIT]

done = {}
if os.path.exists(OUT):
    done = json.load(open(OUT, encoding="utf-8"))
print(f"candidatos {len(apps)}, já em cache {len(done)}", flush=True)

lock = threading.Lock()
todo = [a["appId"] for a in apps if a["appId"] not in done]

def job(pid):
    for attempt in range(3):
        try:
            d = app_detail(pid, lang="en", country="us")
            rec = {
                "title": d.get("title"),
                "genre": d.get("genre"),
                "installs": d.get("installs"),
                "realInstalls": d.get("realInstalls"),
                "developer": d.get("developer"),
            }
            with lock:
                done[pid] = rec
            return True
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return False

n_ok = n_fail = 0
with ThreadPoolExecutor(max_workers=6) as ex:
    futs = [ex.submit(job, p) for p in todo]
    for i, f in enumerate(as_completed(futs), 1):
        if f.result():
            n_ok += 1
        else:
            n_fail += 1
        if i % 200 == 0:
            print(f"  {i}/{len(todo)} (ok {n_ok}, falhas {n_fail})", flush=True)
            with lock:
                json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)

json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print(f"salvo: {len(done)} detalhes ({n_ok} novos ok, {n_fail} falhas)")
