#!/usr/bin/env python3
"""Coleta candidatos na Play Store via busca e ranqueia por número de downloads."""
import json, os, re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from google_play_scraper import search

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)

COUNTRIES = ["us", "br", "in", "id", "mx"]
LANGS = {"us": "en", "br": "pt", "in": "en", "id": "id", "mx": "es"}
N_HITS = 60

def load_keywords():
    with open(os.path.join(HERE, "keywords.txt"), encoding="utf-8") as f:
        kws = [l.strip() for l in f if l.strip()]
    return list(dict.fromkeys(kws))

def parse_installs(s):
    if not s:
        return 0
    m = re.search(r"([\d.,]+)", str(s))
    if not m:
        return 0
    digits = re.sub(r"[^\d]", "", m.group(1))
    return int(digits) if digits else 0

lock = threading.Lock()
pool = {}

def add(hit, country, kw):
    aid = hit.get("appId")
    if not aid:
        return
    inst = parse_installs(hit.get("installs"))
    with lock:
        cur = pool.get(aid)
        rec = {
            "appId": aid,
            "name": hit.get("title"),
            "genre": hit.get("genre"),
            "installs": inst,
            "installsText": hit.get("installs"),
            "developer": hit.get("developer"),
        }
        if cur is None:
            pool[aid] = rec
        else:
            if inst > cur["installs"]:
                cur["installs"] = inst
                cur["installsText"] = rec["installsText"]
            for k in ("name", "genre", "developer"):
                if not cur.get(k) and rec.get(k):
                    cur[k] = rec[k]

def job(args):
    kw, country = args
    for attempt in range(3):
        try:
            res = search(kw, lang=LANGS[country], country=country, n_hits=N_HITS)
            for hit in res:
                add(hit, country, kw)
            return (kw, country, len(res))
        except Exception as e:
            if attempt == 2:
                return (kw, country, -1)
            time.sleep(1.5 * (attempt + 1))

def main():
    kws = load_keywords()
    tasks = [(kw, c) for kw in kws for c in COUNTRIES]
    print(f"{len(kws)} keywords x {len(COUNTRIES)} países = {len(tasks)} buscas", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(job, t) for t in tasks]
        for f in as_completed(futs):
            done += 1
            if done % 100 == 0:
                print(f"  {done}/{len(tasks)} buscas, {len(pool)} apps únicos", flush=True)
    apps = sorted(pool.values(), key=lambda a: -a["installs"])
    with open(os.path.join(OUT, "apps_raw.json"), "w", encoding="utf-8") as f:
        json.dump(apps, f, ensure_ascii=False, indent=1)
    print(f"TOTAL {len(apps)} apps únicos -> data/apps_raw.json")

if __name__ == "__main__":
    main()
