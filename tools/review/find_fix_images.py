#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Find replacement-image CANDIDATES for the items the human marked 'fix' (find a new / clearer image).

  python tools/review/find_fix_images.py
-> data/expansion/audit/fix_proposals.json  {kind: {id: {name, note, old, cands:[{url,label,src,file}]}}}

Sources: English Wikipedia search -> lead image (thumbnail 1000px); Wikidata exact-label entity -> P154 (logo) / P18 / P3383 (poster).
Nothing is applied: build_fix_page.py shows old vs candidates and the human picks.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "data")
EXP = os.path.join(DATA, "expansion")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (personal trivia game; image lookup)"}
BAD = re.compile(r"emoji|icon|flag_of|map_of|commons-logo|wikimedia|question_mark|ambox|disambig|increase|decrease|edit-", re.I)


def jget(url):
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(2 * (a + 1))
    return {}


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def variants(name):
    out = [name]
    m = re.findall(r"\(([^()]*[A-Za-z][^()]*)\)", name)
    base = re.sub(r"\([^()]*\)", "", name).strip()
    for x in m + [base]:
        if x and x not in out:
            out.append(x.strip())
    for x in list(out):
        for p in re.split(r"\s*/\s*", x):
            if p and p not in out:
                out.append(p)
    return [x for x in out if re.search(r"[A-Za-z]", x)]


def thumb_of(fname, w=1000):
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fname.replace(" ", "_")) + "?width=%d" % w


def wp_search(q, n=4):
    d = jget("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrlimit": n,
         "prop": "pageimages|description", "piprop": "thumbnail|name", "pithumbsize": 1000, "redirects": 1}))
    pages = sorted((d.get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99))
    return pages


def wd_cands(name, logo=False, poster=False):
    q = urllib.parse.urlencode({"action": "wbsearchentities", "search": name, "language": "en", "limit": 5, "format": "json", "type": "item"})
    res = jget("https://www.wikidata.org/w/api.php?" + q).get("search", [])
    if not res:
        return []
    ents = jget("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "wbgetentities", "ids": "|".join(c["id"] for c in res), "props": "claims|labels|descriptions|sitelinks", "languages": "en", "format": "json"})).get("entities", {})
    out = []
    for c in res:
        e = ents.get(c["id"], {})
        lab = (e.get("labels", {}).get("en", {}) or {}).get("value", "")
        if norm(lab) != norm(name) or len(e.get("sitelinks", {})) < 4:
            continue
        props = ("P154", "P8972", "P18") if logo else (("P3383", "P18") if poster else ("P18", "P154"))
        for p in props:
            for cl in e.get("claims", {}).get(p, [])[:2]:
                v = cl.get("mainsnak", {}).get("datavalue", {}).get("value")
                if isinstance(v, str) and not BAD.search(v):
                    out.append({"url": thumb_of(v), "label": lab + " — " + ((e.get("descriptions", {}).get("en", {}) or {}).get("value", "")), "src": "wikidata " + p, "file": v})
        if out:
            break
    return out


def gather(names, kind, extra_q=""):
    cands, seen = [], set()

    def add(c):
        k = c["file"].lower()
        if k in seen or BAD.search(c["file"]):
            return
        seen.add(k)
        cands.append(c)

    for nm in names[:3]:
        for c in wd_cands(nm, logo=(kind == "logo"), poster=(kind == "movie")):
            add(c)
        time.sleep(0.2)
    for nm in names[:2]:
        for p in wp_search((nm + " " + extra_q).strip(), 3):
            t = (p.get("thumbnail") or {}).get("source")
            if not t or norm(nm)[:6] not in norm(p.get("title", "")) :
                continue
            add({"url": t, "label": p.get("title", "") + " — " + (p.get("description") or ""), "src": "wikipedia", "file": p.get("pageimage", t)})
        time.sleep(0.2)
    if kind in ("movie", "anime", "other") and len(cands) < 2:
        # non-free lead images (film posters) are hidden from pageimages; the REST summary still returns them
        for nm in names[:2]:
            for p in wp_search((nm + " " + extra_q).strip(), 3)[:2]:
                if norm(nm)[:6] not in norm(p.get("title", "")):
                    continue
                sm = jget("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(p["title"].replace(" ", "_"), safe=""))
                t = (sm.get("thumbnail") or {}).get("source")
                if t:
                    big = re.sub(r"/(\d+)px-", "/800px-", t)
                    add({"url": big, "label": sm.get("title", "") + " — " + (sm.get("description") or ""), "src": "wikipedia-summary", "file": t.rsplit("/", 1)[-1]})
                time.sleep(0.2)
    return cands[:5]


def main():
    L_ = lambda p: json.load(open(p, encoding="utf-8"))
    P = {r["image_id"]: r for r in L_(os.path.join(DATA, "Picture_MasterData.json"))}
    LG = {r["id"]: r for r in L_(os.path.join(DATA, "Logo_MasterData.json"))}
    G = {g["code"]: g for g in L_(os.path.join(DATA, "Geography_MasterData.json"))}
    fin = L_(os.path.join(ROOT, "lenlearn-web", "scripts", "image-final.json"))
    out = {"picture": {}, "logo": {}, "landmark": {}}
    cache_p = os.path.join(EXP, "audit", "fix_proposals.json")
    if os.path.exists(cache_p):
        out = L_(cache_p)
    for kind in ("picture", "logo", "landmark"):
        for f in L_(os.path.join(EXP, "master_fix_%s.json" % kind)):
            i = f["id"]
            if i in out[kind]:
                continue
            if kind == "picture":
                r = P[i]
                cat = r["category"]
                names = variants(r["answer_name"])
                k = "movie" if cat == "Movies & Series" else "anime" if cat.startswith("Anime") else "other"
                xq = {"movie": "film", "anime": "anime", "other": ""}[k]
                if cat.startswith("K-Pop"):
                    xq = "band"
                if cat.startswith("Thai Celebs"):
                    xq = "Thai"
                old = fin["pictures"].get(i) or r["image_url"]
                cands = gather(names, k, xq)
                nm = r["answer_name"]
            elif kind == "logo":
                r = LG[i]
                names = variants(r["brand_name"])
                if r["brand_name"].startswith("Twitter"):
                    names = ["X", "Twitter"]
                old = r["logo_url"]
                cands = gather(names, "logo", "logo")
                nm = r["brand_name"]
            else:
                r = G[i]
                names = variants(r["name_en"])
                old = (r.get("media_urls") or {}).get("photo") or ""
                cands = gather(names, "landmark", "")
                nm = r["name_th"] + " / " + r["name_en"]
            out[kind][i] = {"name": nm, "note": f.get("note", ""), "old": old, "cands": cands}
            print(kind, i, nm, len(cands), flush=True)
            json.dump(out, open(cache_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: (len(v), sum(1 for x in v.values() if x["cands"])) for k, v in out.items()})


if __name__ == "__main__":
    main()
