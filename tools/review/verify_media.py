#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extra checks for logo / picture candidates (the basic validator only checks fields + URLs).

  python tools/expansion/verify_media.py logo|picture
-> data/expansion/<kind>_verify_report.json  {id: {status, bad[], warn[], extra{}}}

Uses Wikidata only: P31 (instance of) labels + number of Wikipedia language editions (fame proxy).
 logo:    reject  when the entity is clearly not a brand/company (university, station, court, city, domain, party...)
          review  when fame is low (< 12 Wikipedia editions) or entity type is unknown/unusual; category sanity
 picture: review  when the hint is shared by many rows (category boilerplate), the Commons file name shares no word
          with the answer, the entity is a person but category is not a people category, or fame is very low
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")
CACHE = os.path.join(ROOT, "tools", "expansion", "cache", "wikidata_verify.json")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game verification)"}

NOT_BRAND = re.compile(
    r"university|college|school|faculty|academy|railway station|metro station|elevated station|court|ministry|government agency|"
    r"parliament|cabinet|army|air force|navy|military|armed forces|political party|top-level domain|\bcity\b|capital|province|"
    r"district|municipality|temple|monastery|church|mosque|hospital|award|pageant|tournament|competition|sports event|treaty|"
    r"human settlement|administrative|negotiation|stock exchange|airport",
    re.I)
BRANDISH = re.compile(r"company|business|brand|enterprise|corporation|airline|bank|manufacturer|retailer|chain|"
                      r"conglomerate|holding|operator|carrier|marque|label|startup|service|restaurant|"
                      r"manufacturing|firm|trade name|financial|brewery|supermarket|department store", re.I)
PEOPLE_CATS = {"K-Pop & T-Pop Idols", "Thai Celebs & Artists"}


def jload(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d if d is not None else {}


def api(params):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (a + 1))
    return {}


def fetch_info(qids):
    cache = jload(CACHE, {})
    need = [q for q in dict.fromkeys(qids) if q and q not in cache]
    for i in range(0, len(need), 50):
        b = need[i:i + 50]
        d = api({"action": "wbgetentities", "ids": "|".join(b), "props": "claims|sitelinks|labels", "languages": "en"}).get("entities", {})
        for q in b:
            e = d.get(q, {})
            p31 = [c["mainsnak"]["datavalue"]["value"]["id"] for c in e.get("claims", {}).get("P31", []) if c.get("mainsnak", {}).get("datavalue")]
            sl = [k for k in e.get("sitelinks", {}) if k.endswith("wiki") and k not in ("commonswiki", "specieswiki", "metawiki", "wikidatawiki", "mediawikiwiki")]
            cache[q] = {"p31": p31, "sitelinks": len(sl), "label": e.get("labels", {}).get("en", {}).get("value", "")}
        time.sleep(0.3)
    # labels for P31 targets
    lab = cache.setdefault("_labels", {})
    tgt = sorted({t for q, v in cache.items() if q != "_labels" for t in v["p31"]} - set(lab))
    for i in range(0, len(tgt), 50):
        b = tgt[i:i + 50]
        d = api({"action": "wbgetentities", "ids": "|".join(b), "props": "labels", "languages": "en"}).get("entities", {})
        for t in b:
            lab[t] = d.get(t, {}).get("labels", {}).get("en", {}).get("value", t)
        time.sleep(0.3)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return cache


def tokens(s):
    return {t for t in re.findall(r"[a-z0-9]{3,}", (s or "").lower())}


def logo():
    rows = jload(os.path.join(EXP, "logo_candidates.json"), [])
    info = fetch_info([r["wikidata_qid"] for r in rows])
    lab = info["_labels"]
    rep = {}
    for r in rows:
        i = info.get(r["wikidata_qid"], {"p31": [], "sitelinks": 0})
        types = [lab.get(t, t) for t in i["p31"]]
        bad, warn = [], []
        tj = " | ".join(types)
        if types and NOT_BRAND.search(tj) and not BRANDISH.search(tj):
            bad.append(f"not a brand/company: {tj[:80]}")
        elif types and NOT_BRAND.search(tj):
            warn.append(f"mixed entity type: {tj[:80]}")
        elif not types:
            warn.append("no 'instance of' on Wikidata")
        # Thai brands often have few Wikipedia editions, so low fame is a review flag, not a reject
        if i["sitelinks"] < 8:
            warn.append(f"obscure: only {i['sitelinks']} Wikipedia editions")
        elif i["sitelinks"] < 20:
            warn.append(f"not very famous: {i['sitelinks']} Wikipedia editions")
        if r.get("is_color_playable") and not r.get("color_palette"):
            bad.append("playable but no palette")
        if not r.get("color_palette"):
            warn.append("no colour palette (colour games will skip it)")
        zc = r.get("zoom_config") or {}
        if zc.get("zoom_level") == 2.8 and zc.get("focus_x") == 50 and zc.get("focus_y") == 50:
            warn.append("zoom_config is the default (not tuned)")
        if r.get("logo_mime") == "image/jpeg":
            warn.append("JPEG logo (may have a photo background)")
        rep[r["id"]] = {"status": "reject" if bad else ("review" if warn else "pass"), "bad": bad, "warn": warn,
                        "types": types[:3], "fame": i["sitelinks"]}
    json.dump(rep, open(os.path.join(EXP, "logo_verify_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("logo", Counter(v["status"] for v in rep.values()))
    c = Counter(re.sub(r"\d+", "N", b)[:50] for v in rep.values() for b in v["bad"])
    for k, n in c.most_common(8): print(f"  {n:4d} {k}")


def picture():
    rows = jload(os.path.join(EXP, "picture_candidates.json"), [])
    info = fetch_info([r["wikidata_qid"] for r in rows])
    lab = info["_labels"]
    hc = Counter(r.get("hint", "") for r in rows)
    rep = {}
    for r in rows:
        i = info.get(r["wikidata_qid"], {"p31": [], "sitelinks": 0})
        types = [lab.get(t, t) for t in i["p31"]]
        bad, warn = [], []
        n = hc[r.get("hint", "")]
        if n >= 4:
            warn.append(f"hint is generic boilerplate shared by {n} rows")
        ans = re.sub(r"\(.*?\)", " ", r["answer_name"]) + " " + " ".join(re.findall(r"\((.*?)\)", r["answer_name"])) + " " + (r.get("accept_aliases") or "")
        if not (tokens(ans) & tokens(r.get("commons_file", ""))):
            warn.append(f"file name {r.get('commons_file','')[:40]!r} shares no word with the answer (check the photo is the right subject)")
        is_person = any(t in ("human",) for t in types)
        if is_person and r["category"] not in PEOPLE_CATS:
            warn.append("entity is a person but category is not a people category")
        if not is_person and r["category"] in PEOPLE_CATS:
            warn.append(f"category is people but entity type is {', '.join(types[:2]) or 'unknown'}")
        if i["sitelinks"] < 8:
            warn.append(f"not famous: {i['sitelinks']} Wikipedia editions")
        if re.search(r"logo|icon|symbol|flag of|coat of arms|diagram|map of", r.get("commons_file", ""), re.I):
            warn.append("file name looks like a logo/diagram, not a photo")
        if r.get("is_logo_graphic"):
            bad.append("flagged is_logo_graphic")
        rep[r["image_id"]] = {"status": "reject" if bad else ("review" if warn else "pass"), "bad": bad, "warn": warn,
                              "types": types[:3], "fame": i["sitelinks"]}
    json.dump(rep, open(os.path.join(EXP, "picture_verify_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("picture", Counter(v["status"] for v in rep.values()))
    c = Counter(re.sub(r"[\"'].*", "", w)[:45] for v in rep.values() for w in v["warn"])
    for k, n in c.most_common(8): print(f"  {n:4d} {k}")


if __name__ == "__main__":
    {"logo": logo, "picture": picture}[sys.argv[1]]()
