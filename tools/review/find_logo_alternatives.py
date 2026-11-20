#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Find clearer logos (symbol/icon, not just the text wordmark) for logo candidates.

  python tools/review/find_logo_alternatives.py
-> data/expansion/logo_alternatives.json  {id: {current:{file,w,h,aspect,url}, wordmark:bool, why, alts:[{file,url,thumb,w,h,aspect,source,license}]}}

Where do alternatives come from (all free files on Wikimedia Commons, never guessed):
  P8972 (small logo or icon) and P2910 (icon) of the brand's Wikidata item,
  other current P154 (logo image) values (skipping ones with an end date = old logos),
  Commons file search 'logo icon symbol emblem' restricted to names containing the brand name.
A logo is flagged 'wordmark' when it is very wide (aspect >= 2.4), or its file name says wordmark/logotype/lettering/text.
Only alternatives that are more compact than the current logo (aspect <= 1.9 and clearly narrower) are offered.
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
EXP = os.path.join(ROOT, "data", "expansion")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game)"}
WORDMARK_NAME = re.compile(r"wordmark|logotype|lettering|\btext\b|typeface|nameplate|wortmarke|lettermark|name[ _-]?logo|_text|\(text\)", re.I)
SYMBOL_NAME = re.compile(r"icon|symbol|emblem|badge|crest|shield|monogram|logomark|pictogram|\bmark\b|app[ _-]?icon|square|avatar|roundel|mascot", re.I)
BAD_NAME = re.compile(r"old|vintage|historic|retro|\b(19|20)\d\d\b|variant|proposed|concept|fake|parody|flag|stamp|building|store|shop|car\b|plane|truck", re.I)
OK_EXT = (".svg", ".png", ".jpg", ".jpeg", ".webp")


def api(base, params, retries=4):
    url = base + "?" + urllib.parse.urlencode({**params, "format": "json"})
    for a in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (a + 1))
    return {}


def wd_files(qids):
    """{qid: [(file, source)]}  from P8972/P2910/P154 (skipping values with an end time)"""
    out = {}
    for i in range(0, len(qids), 50):
        b = qids[i:i + 50]
        ents = api("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": "|".join(b), "props": "claims"}).get("entities", {})
        for q in b:
            cl = ents.get(q, {}).get("claims", {})
            res = []
            for prop, src in (("P8972", "wikidata small logo/icon (P8972)"), ("P2910", "wikidata icon (P2910)"), ("P154", "wikidata logo (P154)")):
                for c in cl.get(prop, []):
                    if c.get("rank") == "deprecated":
                        continue
                    if "P582" in c.get("qualifiers", {}):  # has an end time -> outdated logo
                        continue
                    v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
                    if isinstance(v, str):
                        res.append((v, src))
            out[q] = res
        time.sleep(0.3)
    return out


def enwiki_titles(qids):
    out = {}
    for i in range(0, len(qids), 50):
        b = qids[i:i + 50]
        ents = api("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": "|".join(b), "props": "sitelinks", "sitefilter": "enwiki"}).get("entities", {})
        for q in b:
            out[q] = (ents.get(q, {}).get("sitelinks", {}).get("enwiki") or {}).get("title")
        time.sleep(0.3)
    return out


def article_logos(title, brand):
    """images used in the brand's own Wikipedia article whose name says logo/emblem/symbol/icon and contains the brand name"""
    if not title:
        return []
    d = api("https://en.wikipedia.org/w/api.php", {"action": "query", "prop": "images", "imlimit": 500, "titles": title, "redirects": 1}).get("query", {})
    toks = [t for t in re.findall(r"[a-z0-9]{3,}", re.sub(r"\(.*?\)", "", brand.lower()))][:2]
    res = []
    for p in d.get("pages", {}).values():
        for im in p.get("images", []):
            t = im["title"][5:]
            tl = t.lower()
            if tl.endswith((".svg", ".png")) and toks and toks[0] in tl and re.search(r"logo|icon|symbol|emblem|badge|crest|monogram", tl):
                res.append((t, "wikipedia article image"))
    return res


def info(files):
    out = {}
    files = list(dict.fromkeys(files))
    for i in range(0, len(files), 40):
        b = files[i:i + 40]
        d = api("https://commons.wikimedia.org/w/api.php", {"action": "query", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
                                                         "iiurlwidth": 400, "titles": "|".join("File:" + f for f in b)}).get("query", {})
        al = {x["from"]: x["to"] for x in d.get("normalized", [])}
        pg = {p["title"]: p for p in d.get("pages", {}).values()}
        for f in b:
            ii = (pg.get(al.get("File:" + f, "File:" + f)) or {}).get("imageinfo")
            if ii:
                m = ii[0]
                lic = ((m.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")
                out[f] = {"w": m.get("width", 0), "h": m.get("height", 0), "mime": m.get("mime", ""), "url": m.get("url", ""),
                          "thumb": m.get("thumburl") or m.get("url", ""), "license": lic, "page": m.get("descriptionurl", "")}
        time.sleep(0.3)
    return out


def norm_file(f):
    return urllib.parse.unquote(f).replace("_", " ").strip().lower()


def main():
    rows = json.load(open(os.path.join(EXP, "logo_candidates.json"), encoding="utf-8"))
    cur_file = {}
    for r in rows:
        m = re.search(r"/File:(.+)$", r.get("commons_page", ""))
        cur_file[r["id"]] = urllib.parse.unquote(m.group(1)).replace("_", " ") if m else ""
    wd = wd_files([r["wikidata_qid"] for r in rows])
    cand = {}
    ent = enwiki_titles([r["wikidata_qid"] for r in rows])
    for r in rows:
        lst = list(wd.get(r["wikidata_qid"], []))
        lst += article_logos(ent.get(r["wikidata_qid"]), r["brand_name"])
        cand[r["id"]] = lst
        time.sleep(0.2)
    all_files = [cur_file[i] for i in cur_file if cur_file[i]] + [f for l in cand.values() for f, _ in l]
    meta = info(all_files)
    out, flagged = {}, 0
    for r in rows:
        cf = cur_file[r["id"]]
        cm = meta.get(cf) or {}
        asp = round(cm["w"] / cm["h"], 2) if cm.get("h") else 0
        why = []
        if asp >= 2.4:
            why.append(f"very wide (aspect {asp})")
        if WORDMARK_NAME.search(cf):
            why.append("file name says wordmark/text")
        wordmark = bool(why)
        alts, seen = [], {norm_file(cf)}
        for f, src in cand[r["id"]]:
            k = norm_file(f)
            m = meta.get(f)
            if k in seen or not m or not m["h"] or not f.lower().endswith(OK_EXT):
                continue
            seen.add(k)
            a = round(m["w"] / m["h"], 2)
            if a > 1.9 or BAD_NAME.search(f) or WORDMARK_NAME.search(f):
                continue
            if asp and a > asp * 0.8 and asp > 1.4:
                continue  # not clearly more compact than the current one
            score = (0 if "P8972" in src else 1 if "P2910" in src else 2 if "P154" in src else 3, 0 if SYMBOL_NAME.search(f) else 1)
            alts.append({"file": f, "url": m["url"], "thumb": m["thumb"], "w": m["w"], "h": m["h"], "aspect": a, "source": src,
                         "license": m["license"], "page": m["page"], "_s": score})
        alts.sort(key=lambda x: x["_s"])
        for a in alts:
            a.pop("_s")
        out[r["id"]] = {"brand": r["brand_name"], "batch": r.get("batch", "kept"), "wordmark": wordmark, "why": why,
                        "current": {"file": cf, "w": cm.get("w"), "h": cm.get("h"), "aspect": asp, "url": r["logo_url"]}, "alts": alts[:4]}
        flagged += 1 if wordmark else 0
    json.dump(out, open(os.path.join(EXP, "logo_alternatives.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    wm = [v for v in out.values() if v["wordmark"]]
    print(f"logos {len(out)}: flagged wordmark {len(wm)}, with >=1 alternative {sum(1 for v in wm if v['alts'])}")
    for v in wm:
        print(f"  {v['brand']:<32} {v['current']['aspect']:<5} alts={len(v['alts'])} {[a['file'][:30] for a in v['alts'][:2]]}")


if __name__ == "__main__":
    main()
