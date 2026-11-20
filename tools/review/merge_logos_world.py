#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Merge the world-famous logo fetch into the reviewed logo set.

  data/expansion/logo_kept.json       logos the human approved (33)
  data/expansion/logo_new_world.json  fetcher output for tools/review/seeds/logos_world.tsv
  -> data/expansion/logo_candidates.json = cleaned kept + new
Rules for NEW rows: >= MIN_FAME Wikipedia editions (worldwide known), not a duplicate of master/kept/each other
(same QID, same brand key, parent/child variants like 'Ford of Europe'), not an obvious non-brand entity,
never a previously rejected id/QID. Zoom is computed from the rendered logo (ink centroid), flagged zoom_source=auto.
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import verify_media as vm  # noqa: E402

EXP = os.path.join(ROOT, "data", "expansion")
MIN_FAME = 30  # Wikipedia language editions; everyday-famous brands are well above this
# for a logo quiz only clearly non-logo entities are excluded (universities, cities, stations, parties ...)
NB2 = re.compile(r"university|college|school|\bcity\b|railway station|metro station|political party|court|ministry|"
                 r"temple|church|human settlement|province|airport|government agency|stock exchange", re.I)
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game)"}

# kept (human-approved) rows that are the SAME brand as a master logo
DUP_OF_MASTER = {"Charoen Pokphand Foods": "CPF", "Charoen Pokphand": "CP", "Bank of Ayudhya": "Krungsri",
                 "Advanced Info Service": "AIS", "Ford of Europe": "Ford", "Ford Germany": "Ford"}
CATEGORY_FIX = [  # keyword in brand name -> better category than the fetcher's FMCG/Airlines
    (r"university|institute|college", "Education"), (r"army|prime minister|royal household|bank of thailand", "Government"),
    (r"channel|radio and television|tv", "Media"), (r"line$|rail link|airport", "Transport"),
    (r"^bangkok$|miss universe", "Other"), (r"centralworld", "Retail"),
]


def L(p, d=None):
    p = os.path.join(EXP, p)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else (d if d is not None else [])


def key(s):
    s = re.sub(r"\(.*?\)", "", s.lower())
    s = re.sub(r"\b(inc|corporation|corp|company|co|ltd|plc|group|gmbh|ag|sa|spa|llc|holdings|motor|motors|the)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def auto_zoom(r):
    """focus = centroid of the 'ink' (non-transparent, non-white pixels) of the rendered logo"""
    from PIL import Image
    m = re.search(r"/File:(.+)$", r.get("commons_page", ""))
    if not m:
        return None
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + m.group(1) + "?width=320"
    for a in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            break
        except Exception:
            time.sleep(2 * (a + 1))
    else:
        return None
    w, h = im.size
    px = im.load()
    xs = ys = n = 0
    x0, y0, x1, y1 = w, h, 0, 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            R, G, B, A = px[x, y]
            if A > 40 and not (R > 242 and G > 242 and B > 242):
                xs += x; ys += y; n += 1
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    if n < 20:
        return None
    frac = max((x1 - x0) / w, (y1 - y0) / h)
    zoom = round(max(2.0, min(3.5, 1.2 / max(frac, 0.2))), 1)
    return {"zoom_level": zoom, "focus_x": round(100 * xs / n / w), "focus_y": round(100 * ys / n / h)}


def main():
    kept = L("logo_kept.json")
    new = L("logo_new_world.json")
    rej = L("logo_rejected.json")
    master = json.load(open(os.path.join(ROOT, "data", "Logo_MasterData.json"), encoding="utf-8"))
    rejected_q = {r["wikidata_qid"] for r in rej}
    rejected_ids = {r["id"] for r in rej}

    # 1. clean the kept rows
    cleaned = []
    for r in kept:
        if r["brand_name"] in DUP_OF_MASTER:
            if r["id"] not in {x["id"] for x in rej}:
                rej.append({**r, "review_note": f"duplicate of master {DUP_OF_MASTER[r['brand_name']]}"})
            continue
        for pat, cat in CATEGORY_FIX:
            if re.search(pat, r["brand_name"], re.I):
                r["category"] = cat; break
        cleaned.append(r)

    # 2. fame + type of new rows
    info = vm.fetch_info([r["wikidata_qid"] for r in new])
    lab = info["_labels"]
    have_q = {r["wikidata_qid"] for r in cleaned}
    have_k = {key(m["brand_name"]) for m in master} | {key(r["brand_name"]) for r in cleaned}
    out, dropped = [], {"low-fame": [], "not-brand": [], "duplicate": [], "rejected-before": []}
    for r in sorted(new, key=lambda x: -info.get(x["wikidata_qid"], {}).get("sitelinks", 0)):
        i = info.get(r["wikidata_qid"], {"p31": [], "sitelinks": 0})
        types = " | ".join(lab.get(t, t) for t in i["p31"])
        k = key(r["brand_name"])
        if r["wikidata_qid"] in rejected_q:
            dropped["rejected-before"].append(r["brand_name"]); continue
        if i["sitelinks"] < MIN_FAME:
            dropped["low-fame"].append(f"{r['brand_name']}({i['sitelinks']})"); continue
        if types and NB2.search(types) and not vm.BRANDISH.search(types):
            dropped["not-brand"].append(f"{r['brand_name']}: {types[:40]}"); continue
        if r["wikidata_qid"] in have_q or k in have_k or any(k.startswith(h) or h.startswith(k) for h in have_k if len(h) >= 5 and len(k) >= 5 and (k.startswith(h) or h.startswith(k))):
            dropped["duplicate"].append(r["brand_name"]); continue
        have_q.add(r["wikidata_qid"]); have_k.add(k)
        r["fame_editions"] = i["sitelinks"]
        out.append(r)
    print("new rows after filters:", len(out), {k: len(v) for k, v in dropped.items()})
    for k, v in dropped.items():
        print("  ", k, v[:40])

    # 3. renumber + auto zoom
    nxt = max(int(re.sub(r"\D", "", r["id"])) for r in cleaned + rej + master if re.sub(r"\D", "", r["id"])) + 1
    for n, r in enumerate(out):
        r["id"] = f"LOGO_{nxt + n}"
        z = auto_zoom(r)
        if z:
            r["zoom_config"] = z; r["zoom_source"] = "auto"
        else:
            r["zoom_source"] = "default"
        r["batch"] = "world"
        time.sleep(0.15)
    json.dump(cleaned + out, open(os.path.join(EXP, "logo_candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rej, open(os.path.join(EXP, "logo_rejected.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("logo_candidates.json:", len(cleaned), "kept +", len(out), "new =", len(cleaned) + len(out))


if __name__ == "__main__":
    main()
