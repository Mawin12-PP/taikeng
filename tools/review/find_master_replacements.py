#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Propose replacement images for master rows that have NO working image (picture 53, logo ~15, thai landmark 5).

  python tools/review/find_master_replacements.py
-> data/expansion/audit/master_replacements.json  {kind: {id: {name, qid, label, file, url, source, desc}}}

Source order: Wikidata image claim (P154 logo for brands, else P18) of the entity whose English label matches,
then the English Wikipedia lead image. Only Commons / Wikimedia-hosted files; the human confirms every proposal
in the master review page before anything is written (apply_master_review.py).
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_media_master as am  # noqa: E402

ROOT = am.ROOT
DATA = am.DATA
OUT = am.OUT
UA = am.UA


def jget(url):
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (a + 1))
    return {}


def wd_search(name):
    q = urllib.parse.urlencode({"action": "wbsearchentities", "search": name, "language": "en", "limit": 6, "format": "json", "type": "item"})
    return jget("https://www.wikidata.org/w/api.php?" + q).get("search", [])


def wd_entities(qids):
    q = urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(qids), "props": "claims|labels|sitelinks|descriptions", "languages": "en", "format": "json"})
    return jget("https://www.wikidata.org/w/api.php?" + q).get("entities", {})


def claim_file(ent, props):
    for p in props:
        for c in ent.get("claims", {}).get(p, []):
            v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
            if isinstance(v, str):
                return v
    return None


def thumb(fname, w=960):
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fname.replace(" ", "_")) + "?width=%d" % w


def en_name(answer):
    m = re.findall(r"\(([^()]*[A-Za-z][^()]*)\)", answer)
    return (m[-1] if m else answer).strip()


def wp_image(title):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "pageimages", "piprop": "name", "redirects": 1})
    d = jget("https://en.wikipedia.org/w/api.php?" + q)
    for p in (d.get("query", {}).get("pages") or {}).values():
        if p.get("pageimage"):
            return p["pageimage"]
    return None


DESC = {
    "Thai Celebs & Artists": r"thai|actor|actress|singer|comedian|presenter|host|television|rapper|model|musician|journalist|entertainer",
    "K-Pop & T-Pop Idols": r"band|group|singer|idol|music|boy|girl",
    "Movies & Series": r"film|series|television|drama|movie|animated|franchise|show",
    "Anime & Manga": r"anime|manga|franchise|series|film|game|card",
    "logo": r"company|brand|business|manufacturer|airline|bank|retail|chain|corporation|label|conglomerate|restaurant|beverage|service|group|maker|producer|brewer|store|firm|enterprise",
}
BADFILE = re.compile(r"emoji|icon|flag_of|map|commons-logo|wikimedia", re.I)


def find(names, kind_key=None, logo=False):
    need = re.compile(DESC.get(kind_key, "."), re.I)
    for name in names:
        cands = wd_search(name)
        if not cands:
            continue
        ents = wd_entities([c["id"] for c in cands])
        best = None
        for c in cands:
            e = ents.get(c["id"], {})
            lab = (e.get("labels", {}).get("en", {}) or {}).get("value", "")
            desc = (e.get("descriptions", {}).get("en", {}) or {}).get("value", "")
            fame = len(e.get("sitelinks", {}))
            exact = re.sub(r"\W+", "", lab.lower()) == re.sub(r"\W+", "", name.lower())
            f = claim_file(e, ("P154", "P8972", "P18") if logo else ("P18", "P154", "P3383", "P41"))
            if not exact or not f or BADFILE.search(f) or not need.search(desc + " " + lab) or fame < 5:
                continue
            sc = min(fame, 80) / 10
            if not best or sc > best[0]:
                best = (sc, c["id"], lab, f, desc, "wikidata")
        if best:
            return best
    return None


def main():
    res = {"picture": {}, "logo": {}, "landmark": {}}
    pa = json.load(open(os.path.join(OUT, "picture_master_audit.json"), encoding="utf-8"))
    P = {r["image_id"]: r for r in json.load(open(os.path.join(DATA, "Picture_MasterData.json"), encoding="utf-8"))}
    la = json.load(open(os.path.join(OUT, "logo_master_audit.json"), encoding="utf-8"))
    L = {r["id"]: r for r in json.load(open(os.path.join(DATA, "Logo_MasterData.json"), encoding="utf-8"))}
    ga = json.load(open(os.path.join(OUT, "landmark_master_audit.json"), encoding="utf-8"))
    G = {g["code"]: g for g in json.load(open(os.path.join(DATA, "Geography_MasterData.json"), encoding="utf-8")) if "landmark" in g["type"]}
    todo = []
    for k, v in pa.items():
        if v["issues"] and "ไม่มีรูปที่ใช้ได้" in v["issues"][0]:
            names = [en_name(P[k]["answer_name"])] + sorted([a.strip() for a in P[k].get("accept_aliases", "").split(",") if re.fullmatch(r"[A-Za-z0-9'&.\- ]{4,}", a.strip())], key=lambda x: -len(x))
            todo.append(("picture", k, names, False, P[k]["category"]))
    for k, v in la.items():
        if v["sev"] == "high":
            todo.append(("logo", k, [L[k]["brand_name"]], True, "logo"))
    for k, v in ga.items():
        if v["issues"] and "ไม่มีรูปที่ใช้ได้" in v["issues"][0]:
            todo.append(("landmark", k, [G[k]["name_en"]], False, None))
    print("to find", len(todo), flush=True)
    for kind, i, names, logo, ck in todo:
        name = names[0]
        if ck == "Thai Celebs & Artists":
            names = [n for n in names if " " in n.strip()]   # a nickname alone ("Mario") matches the wrong person
        r = find(names, ck, logo) if names else None
        if not r:
            print("  none:", kind, i, name, flush=True)
            continue
        sc, qid, lab, f, desc, src = r
        res[kind][i] = {"name": name, "qid": qid, "label": lab, "file": f, "url": thumb(f), "source": src, "desc": desc}
        print("  ", kind, i, name, "->", lab, f, src, flush=True)
        time.sleep(0.3)
    json.dump(res, open(os.path.join(OUT, "master_replacements.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in res.items()})


if __name__ == "__main__":
    main()
