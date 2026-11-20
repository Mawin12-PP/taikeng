#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Add Simple Icons symbols (CC0 SVG brand icons + official brand colour) as logo alternatives.

Why: most famous brand symbols (Ferrari horse, Porsche crest, Lexus L ...) are NOT free on Wikimedia Commons, so the
Wikidata logo is often only the text wordmark. Simple Icons (https://simpleicons.org, CC0) carries the symbol for ~3,400 brands.
Trademarks stay with the brand owners (same as any logo quiz).

  python tools/review/simple_icons_alts.py
-> data/expansion/logo_assets/<slug>.svg   (icon filled with the official brand colour, self-hosted, ~1 KB each)
-> logo_alternatives.json: a 'Simple Icons' alternative is put FIRST for every matched brand
Matching is by normalised name against the icon title and its aliases (aka); no fuzzy guessing.
"""
import json
import os
import re
import time
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")
ASSETS = os.path.join(EXP, "logo_assets")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game)"}
VER = "16.37.0"
CDN = f"https://cdn.jsdelivr.net/npm/simple-icons@{VER}"


def get(url):
    for a in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        except Exception:
            time.sleep(2 * (a + 1))
    return b""


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"\b(inc|corporation|corp|company|co|ltd|plc|group|gmbh|ag|sa|spa|llc|holdings|motors?|the|automotive|lagonda|communications|international|airways|airlines|entertainment|studios?|animation)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def slug_of(title):
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    t = t.replace("+", "plus").replace(".", "dot").replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", t)


def main():
    data = json.loads(get(CDN + "/data/simple-icons.json").decode("utf-8"))
    idx = {}
    for ic in data:
        slug = ic.get("slug") or slug_of(ic["title"])
        names = [ic["title"]] + list((ic.get("aliases") or {}).get("aka", [])) + [d["title"] for d in (ic.get("aliases") or {}).get("dup", [])]
        for n in names:
            idx.setdefault(key(n), (ic, slug))
    alts = json.load(open(os.path.join(EXP, "logo_alternatives.json"), encoding="utf-8"))
    rows = {r["id"]: r for r in json.load(open(os.path.join(EXP, "logo_candidates.json"), encoding="utf-8"))}
    os.makedirs(ASSETS, exist_ok=True)
    n = 0
    for lid, a in alts.items():
        r = rows.get(lid)
        if not r:
            continue
        hit = idx.get(key(r["brand_name"]))
        if not hit:
            continue
        ic, slug = hit
        svg = get(f"{CDN}/icons/{slug}.svg").decode("utf-8", "ignore")
        if "<svg" not in svg:
            continue
        hexc = ic["hex"].upper()
        svg = svg.replace("<svg ", f'<svg fill="#{hexc}" ', 1)
        path = os.path.join(ASSETS, slug + ".svg")
        open(path, "w", encoding="utf-8").write(svg)
        a["alts"] = [x for x in a["alts"] if x.get("source") != "Simple Icons"]
        a["alts"].insert(0, {"file": f"{ic['title']} (Simple Icons)", "url": f"logo_assets/{slug}.svg", "thumb": f"../logo_assets/{slug}.svg",
                             "w": 24, "h": 24, "aspect": 1.0, "source": "Simple Icons", "license": "CC0 (icon); brand colour #" + hexc,
                             "page": f"https://simpleicons.org/?q={slug}", "hex": "#" + hexc, "slug": slug})
        a["alts"] = a["alts"][:4]
        n += 1
        time.sleep(0.1)
    json.dump(alts, open(os.path.join(EXP, "logo_alternatives.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Simple Icons symbol found for {n} of {len(alts)} logos")
    miss = [a["brand"] for a in alts.values() if a["batch"] == "world" and not any(x.get("source") == "Simple Icons" for x in a["alts"])]
    print("world logos with no Simple Icons match:", len(miss), miss[:60])


if __name__ == "__main__":
    main()
