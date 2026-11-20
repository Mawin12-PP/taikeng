#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Add Thai names + accepted answers to logo candidates from Wikidata (th label, th/en aliases).

  python tools/review/enrich_logo_names.py
-> logo_candidates.json gets:  name_th, name_th_source ('wikidata'|''), accept_aliases ("a, b, c")
   data/expansion/logo_names_missing.json = rows with no Thai name on Wikidata (to be filled by hand)
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game)"}
THAI = re.compile(r"[฀-๿]")


def api(params):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (a + 1))
    return {}


def main():
    cp = os.path.join(EXP, "logo_candidates.json")
    rows = json.load(open(cp, encoding="utf-8"))
    qids = [r["wikidata_qid"] for r in rows]
    ent = {}
    for i in range(0, len(qids), 50):
        d = api({"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]), "props": "labels|aliases", "languages": "th|en"})
        ent.update(d.get("entities", {}))
        time.sleep(0.3)
    missing = []
    for r in rows:
        e = ent.get(r["wikidata_qid"], {})
        th = (e.get("labels", {}).get("th") or {}).get("value", "")
        if th and not THAI.search(th):
            th = ""
        th_al = [a["value"] for a in e.get("aliases", {}).get("th", [])]
        en_al = [a["value"] for a in e.get("aliases", {}).get("en", [])]
        names = []
        for n in [th] + th_al + [r["brand_name"]] + en_al[:4]:
            n = (n or "").strip().replace(",", " ")
            if n and len(n) <= 40 and len(names) < 10 and n.lower() not in {x.lower() for x in names}:
                names.append(n)
        r["name_th"] = th
        r["name_th_source"] = "wikidata" if th else ""
        r["accept_aliases"] = ", ".join(names)
        if not th:
            missing.append({"id": r["id"], "brand_name": r["brand_name"], "category": r["category"]})
    json.dump(rows, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(missing, open(os.path.join(EXP, "logo_names_missing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"logos {len(rows)}: Thai name from Wikidata {len(rows) - len(missing)}, missing {len(missing)}")
    print([m["brand_name"] for m in missing][:60])


if __name__ == "__main__":
    main()
