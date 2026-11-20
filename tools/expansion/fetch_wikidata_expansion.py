#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Expand LOGO / PICTURE / PLACE (landmark) master data from Wikipedia + Wikidata + Wikimedia Commons.

WHY: the old master data picked image URLs by hand and many were dead or showed the WRONG thing
(e.g. "Doraemon" pointing at a Hong Kong harbour photo). Here the image always comes from the
entity's OWN Wikidata property (P18 image / P154 logo), so photo and answer cannot mismatch.
Entities without such an image are SKIPPED, never guessed.

Usage (repo root):
  python tools/expansion/fetch_wikidata_expansion.py logos    --seed tools/expansion/seeds/logos.tsv
  python tools/expansion/fetch_wikidata_expansion.py pictures --seed tools/expansion/seeds/pictures.tsv
  python tools/expansion/fetch_wikidata_expansion.py places   --seed tools/expansion/seeds/places.tsv

Seed files: TAB separated, header row, first column = EXACT English Wikipedia article title.
  logos.tsv     title  category                    (Tech, F&B, Fashion, Automotive, Retail, Bank, ...)
  pictures.tsv  title  category                    (one of the 7 picture categories)
  places.tsv    title  kind                        (kind = thai | world)

Outputs -> data/expansion/{logo,picture,place}_candidates.json (+ *_skipped.json with the reason).
Resumable: every API answer is cached in tools/expansion/cache/wikimedia.json.
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(DATA, "expansion")
CACHE_PATH = os.path.join(HERE, "cache", "wikimedia.json")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (https://github.com/trivia-game; dev@trivia.org)"}
PIC_CATS = ["Anime & Manga", "K-Pop & T-Pop Idols", "Thai Celebs & Artists", "Movies & Series",
            "Food & Snacks", "Animals & Viral Creatures", "Everyday Items"]
IMG_MIME = {"image/jpeg", "image/png", "image/webp", "image/svg+xml"}

try:
    _CACHE = json.load(open(CACHE_PATH, encoding="utf-8"))
except Exception:
    _CACHE = {}
_last = [0.0]


def save_cache():
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    json.dump(_CACHE, open(CACHE_PATH, "w", encoding="utf-8"), ensure_ascii=False)


def api(url, retries=4):
    if url in _CACHE:
        return _CACHE[url]
    for a in range(retries):
        wait = 0.35 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            _CACHE[url] = d
            return d
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(5 * (a + 1))
        except Exception:
            time.sleep(3 * (a + 1))
    return None


def norm(s):
    return re.sub(r"[\s\.,!?'\"()\[\]\-–—:;_&/]+", "", (s or "").lower())


def brand_key(s):
    s = re.sub(r"[,\s]+(inc|ltd|llc|corp|corporation|co|company|plc|ag|sa|gmbh|limited)\.?$", "", (s or "").strip(), flags=re.I)
    return norm(s)


def clean_url(u):
    return u.split("?")[0]


def batches(xs, n=50):
    xs = list(xs)
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def q(**kw):
    return urllib.parse.urlencode(kw)


# ---------------- Wikipedia / Wikidata / Commons ----------------
def resolve_titles(titles):
    """English Wikipedia title -> (qid, final_title, is_disambiguation)."""
    out = {}
    for b in batches(titles):
        d = api("https://en.wikipedia.org/w/api.php?" + q(action="query", format="json", redirects=1, prop="pageprops",
                                                             ppprop="wikibase_item|disambiguation", titles="|".join(b))) or {}
        qd = d.get("query", {})
        alias = {x["from"]: x["to"] for x in qd.get("normalized", [])}
        redir = {x["from"]: x["to"] for x in qd.get("redirects", [])}
        pages = {p["title"]: p for p in qd.get("pages", {}).values()}
        for t in b:
            f = alias.get(t, t)
            f = redir.get(f, f)
            p = pages.get(f)
            if p and "missing" not in p:
                pp = p.get("pageprops", {})
                out[t] = (pp.get("wikibase_item"), f, "disambiguation" in pp)
    return out


def entities(ids):
    out = {}
    ids = [i for i in dict.fromkeys(ids) if i]
    for b in batches(ids):
        d = api("https://www.wikidata.org/w/api.php?" + q(action="wbgetentities", format="json", ids="|".join(b),
                                                            props="labels|aliases|descriptions|claims|sitelinks",
                                                            languages="th|en", sitefilter="thwiki|enwiki")) or {}
        out.update(d.get("entities", {}))
    return out


def claims(ent, pid):
    vals = []
    for c in (ent.get("claims") or {}).get(pid, []):
        if c.get("rank") == "deprecated":
            continue
        dv = (c.get("mainsnak") or {}).get("datavalue")
        if dv:
            vals.append((c.get("rank") == "preferred", dv["value"]))
    vals.sort(key=lambda x: not x[0])
    return [v for _, v in vals]


def label(ent, lang):
    return ((ent.get("labels") or {}).get(lang) or {}).get("value") or ""


def thai_name(ent):
    return label(ent, "th") or (((ent.get("sitelinks") or {}).get("thwiki") or {}).get("title") or "")


def aliases(ent):
    xs = [label(ent, "th"), label(ent, "en")]
    for lg in ("th", "en"):
        xs += [a["value"] for a in (ent.get("aliases") or {}).get(lg, [])]
    xs.append(((ent.get("sitelinks") or {}).get("thwiki") or {}).get("title") or "")
    seen, out = set(), []
    for x in xs:
        x = re.sub(r"\s*\(.*?\)\s*$", "", x).strip()
        if x and norm(x) not in seen:
            seen.add(norm(x))
            out.append(x)
    return out


def commons_info(filenames, width=960):
    out = {}
    for b in batches(filenames):
        d = api("https://commons.wikimedia.org/w/api.php?" + q(action="query", format="json", prop="imageinfo",
                                                                 iiprop="url|mime|size|extmetadata", iiurlwidth=width,
                                                                 titles="|".join("File:" + f for f in b))) or {}
        qd = d.get("query", {})
        alias = {x["from"]: x["to"] for x in qd.get("normalized", [])}
        pages = {p["title"]: p for p in qd.get("pages", {}).values()}
        for f in b:
            t = alias.get("File:" + f, "File:" + f)
            p = pages.get(t)
            ii = (p or {}).get("imageinfo")
            if ii:
                out[f] = ii[0]
    return out


def license_of(ii):
    m = ii.get("extmetadata") or {}
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()  # noqa: E731
    return {"license": strip((m.get("LicenseShortName") or {}).get("value")),
            "attribution": strip((m.get("Artist") or {}).get("value"))[:200],
            "commons_page": ii.get("descriptionurl", "")}


def extracts(titles, lang="en"):
    out = {}
    for b in batches(titles, 20):
        d = api(f"https://{lang}.wikipedia.org/w/api.php?" + q(action="query", format="json", prop="extracts", exintro=1,
                                                              explaintext=1, exlimit=20, redirects=1, titles="|".join(b))) or {}
        qd = d.get("query", {})
        alias = {x["from"]: x["to"] for x in qd.get("normalized", [])}
        redir = {x["from"]: x["to"] for x in qd.get("redirects", [])}
        pages = {p["title"]: p for p in qd.get("pages", {}).values()}
        for t in b:
            f = redir.get(alias.get(t, t), alias.get(t, t))
            ex = (pages.get(f) or {}).get("extract") or ""
            out[t] = re.sub(r"\s+", " ", ex).strip()[:600]
    return out


def url_ok(url, retries=4):
    for a in range(retries):
        try:
            time.sleep(0.15)
            req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-256"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status in (200, 206) and (r.headers.get("Content-Type") or "").startswith("image/")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(4 * (a + 1))
                continue
            return False
        except Exception:
            time.sleep(1)
    return False


def read_seed(path):
    return [r for r in csv.DictReader(open(path, encoding="utf-8-sig"), delimiter="\t") if (r.get("title") or "").strip()]


def load_master(name):
    return json.load(open(os.path.join(DATA, f"{name}_MasterData.json"), encoding="utf-8"))


def write(name, ok, skipped):
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(ok, open(os.path.join(OUT_DIR, f"{name}_candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(skipped, open(os.path.join(OUT_DIR, f"{name}_skipped.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    save_cache()
    print("DONE", name, {"ok": len(ok), "skipped": len(skipped)}, dict(Counter(s["reason"] for s in skipped)))


def common(seed, pids):
    """Resolve seed -> entity + chosen image file. Returns list of dicts and skipped list."""
    res = resolve_titles([s["title"].strip() for s in seed])
    ents = entities([v[0] for v in res.values()])
    items, skipped = [], []
    for s in seed:
        t = s["title"].strip()
        r = res.get(t)
        if not r:
            skipped.append({"title": t, "reason": "no-wikipedia-page"}); continue
        qid, final, dis = r
        if dis or not qid or qid not in ents:
            skipped.append({"title": t, "reason": "disambiguation-or-no-wikidata"}); continue
        e = ents[qid]
        files = []
        for p in pids:
            files += [v for v in claims(e, p) if isinstance(v, str)]
        items.append({"seed": s, "title": t, "wiki_title": final, "qid": qid, "ent": e, "files": files})
    return items, skipped


def pick_file(files, infos, prefer_svg=False, min_w=0):
    cands = [(f, infos[f]) for f in files if f in infos and infos[f].get("mime") in IMG_MIME]
    cands = [(f, i) for f, i in cands if i.get("width", 0) >= min_w]
    if prefer_svg:
        cands.sort(key=lambda x: x[1].get("mime") != "image/svg+xml")
    return cands[0] if cands else (None, None)


# ---------------- LOGOS ----------------
def svg_palette(url, retries=4):
    txt = ""
    for a in range(retries):
        try:
            time.sleep(0.15)
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                txt = r.read(400000).decode("utf-8", "ignore")
                break
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(4 * (a + 1))
                continue
            return []
        except Exception:
            return []
    if not txt:
        return []
    cnt = Counter()
    for h in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", txt):
        h = h.lower()
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        cnt[h] += 1
    out = [f"#{h.upper()}" for h, _ in cnt.most_common(8) if h not in ("ffffff",)]
    return out[:4]


def mono(hexc):
    r, g, b = (int(hexc.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    mx = max(r, g, b)
    return (mx - min(r, g, b)) <= 15 or (mx and (mx - min(r, g, b)) / mx < 0.10)


def do_logos(a):
    seed = read_seed(a.seed)
    master = load_master("Logo")
    have = {brand_key(m["brand_name"]) for m in master}
    nxt = max(int(m["id"].split("_")[1]) for m in master) + 1
    items, skipped = common(seed, ["P154", "P8972"])
    infos = commons_info({f for i in items for f in i["files"]})
    ok = []
    for i in items:
        brand = label(i["ent"], "en") or i["wiki_title"]
        if brand_key(brand) in have or brand_key(i["title"]) in have:
            skipped.append({"title": i["title"], "reason": "duplicate-of-master"}); continue
        f, ii = pick_file(i["files"], infos, prefer_svg=True)
        if not f:
            skipped.append({"title": i["title"], "reason": "no-logo-image-on-wikidata"}); continue
        url = clean_url(ii["url"])
        pal = svg_palette(url) if ii["mime"] == "image/svg+xml" else []
        if not url_ok(url):
            skipped.append({"title": i["title"], "reason": "logo-url-unreachable"}); continue
        ok.append({
            "id": f"LOGO_{nxt:03d}", "brand_name": brand, "category": i["seed"].get("category", "").strip() or "Other",
            "logo_url": url, "color_palette": ", ".join(pal),
            "is_color_playable": bool(pal) and not all(mono(c) for c in pal),
            "zoom_config": {"zoom_level": 2.8, "focus_x": 50, "focus_y": 50},
            "zoom_needs_review": True, "wikidata_qid": i["qid"], "logo_mime": ii["mime"], **license_of(ii),
        })
        have.add(brand_key(brand)); nxt += 1
    write("logo", ok, skipped)


# ---------------- PICTURES ----------------
def do_pictures(a):
    seed = read_seed(a.seed)
    master = load_master("Picture")
    have = {norm(re.sub(r"\(.*?\)", "", m["answer_name"])) for m in master} | {norm(m["answer_name"]) for m in master}
    nxt = {}
    for m in master:
        k, n = m["image_id"].rsplit("_", 1)
        nxt[k] = max(nxt.get(k, 0), int(n))
    prefix = {"Anime & Manga": "pic_anime", "K-Pop & T-Pop Idols": "pic_idol", "Thai Celebs & Artists": "pic_celeb", "Movies & Series": "pic_movie",
              "Food & Snacks": "pic_food", "Animals & Viral Creatures": "pic_animal", "Everyday Items": "pic_item"}
    for m in master:  # learn real prefixes from master
        prefix[m["category"]] = m["image_id"].rsplit("_", 1)[0]
    items, skipped = common(seed, ["P18"])
    infos = commons_info({f for i in items for f in i["files"]})
    th_titles = {i["title"]: thai_name(i["ent"]) for i in items}
    ex_en = extracts([i["wiki_title"] for i in items], "en")
    ex_th = extracts([t for t in th_titles.values() if t], "th")
    ok = []
    for i in items:
        cat = i["seed"].get("category", "").strip()
        if cat not in PIC_CATS:
            skipped.append({"title": i["title"], "reason": f"bad-category:{cat}"}); continue
        en, th = label(i["ent"], "en") or i["wiki_title"], thai_name(i["ent"])
        if norm(en) in have or (th and norm(th) in have):
            skipped.append({"title": i["title"], "reason": "duplicate-of-master"}); continue
        f, ii = pick_file(i["files"], infos, min_w=700)
        if not f or ii["mime"] == "image/svg+xml":
            skipped.append({"title": i["title"], "reason": "no-photo-on-wikidata(P18)"}); continue
        url = clean_url(ii.get("thumburl") or ii["url"])
        if not url_ok(url):
            skipped.append({"title": i["title"], "reason": "image-url-unreachable"}); continue
        pre = prefix[cat]
        nxt[pre] = nxt.get(pre, 0) + 1
        al = aliases(i["ent"])
        ok.append({
            "image_id": f"{pre}_{nxt[pre]:03d}", "category": cat,
            "answer_name": f"{th} ({en})" if th and th != en else en,
            "accept_aliases": ", ".join(al), "image_url": url,
            "hint": "",  # AGENT MUST FILL (Thai, from source_extract_*; must NOT contain the answer name)
            "is_photo_verified": True, "is_logo_graphic": False, "is_playable": True,
            "needs_thai_name": not th, "wikidata_qid": i["qid"], "commons_file": f,
            "source_extract_th": ex_th.get(th_titles[i["title"]], ""), "source_extract_en": ex_en.get(i["wiki_title"], ""),
            **license_of(ii),
        })
        have.add(norm(en))
    write("picture", ok, skipped)


# ---------------- PLACES ----------------
def do_places(a):
    seed = read_seed(a.seed)
    master = load_master("Geography")
    have = {norm(m["name_en"]) for m in master if m["type"] in ("thai_landmark", "world_landmark")}
    prov = {m["name_th"]: m for m in master if m["type"] == "province"}
    cont = {norm(m["name_en"]): m["region"] for m in master if m["type"] == "country"}
    nxt = {"TLM": 0, "WLM": 0}
    for m in master:
        mm = re.match(r"(TLM|WLM)_(\d+)_", m["code"])
        if mm:
            nxt[mm.group(1)] = max(nxt[mm.group(1)], int(mm.group(2)))
    items, skipped = common(seed, ["P18"])
    # admin hierarchy (P131) up to 4 levels, country (P17)
    ctx = {}
    frontier = {i["qid"]: i["ent"] for i in items}
    chain = {qid: [] for qid in frontier}
    cur = {qid: qid for qid in frontier}
    cache_e = dict(frontier)
    for _ in range(4):
        need = {}
        for qid, c in cur.items():
            for v in claims(cache_e[c], "P131")[:1] if c in cache_e else []:
                need[qid] = v["id"]
        fetched = entities(need.values())
        cache_e.update(fetched)
        for qid, nid in need.items():
            if nid in cache_e:
                chain[qid].append(cache_e[nid]); cur[qid] = nid
    country_ids = {qid: (claims(ent, "P17")[:1] or [{}])[0].get("id") for qid, ent in frontier.items()}
    cache_e.update(entities(country_ids.values()))
    infos = commons_info({f for i in items for f in i["files"]})
    ex_en = extracts([i["wiki_title"] for i in items], "en")
    ok = []
    for i in items:
        kind = (i["seed"].get("kind") or "").strip()
        en, th = label(i["ent"], "en") or i["wiki_title"], thai_name(i["ent"])
        if kind not in ("thai", "world"):
            skipped.append({"title": i["title"], "reason": f"bad-kind:{kind}"}); continue
        if norm(en) in have:
            skipped.append({"title": i["title"], "reason": "duplicate-of-master"}); continue
        co = claims(i["ent"], "P625")
        if not co:
            skipped.append({"title": i["title"], "reason": "no-coordinates"}); continue
        f, ii = pick_file(i["files"], infos, min_w=700)
        if not f or ii["mime"] == "image/svg+xml":
            skipped.append({"title": i["title"], "reason": "no-photo-on-wikidata(P18)"}); continue
        url = clean_url(ii.get("thumburl") or ii["url"])
        if not url_ok(url):
            skipped.append({"title": i["title"], "reason": "image-url-unreachable"}); continue
        if not th:
            th = (i["seed"].get("name_th") or "").strip()
        if not th:
            skipped.append({"title": i["title"], "reason": "no-thai-name"}); continue
        lat, lon = round(co[0]["latitude"], 4), round(co[0]["longitude"], 4)
        base = {"name_th": th, "name_en": en, "latitude": lat, "longitude": lon,
                "wikidata_qid": i["qid"], "commons_file": f, "source_extract_en": ex_en.get(i["wiki_title"], ""), **license_of(ii)}
        short = re.sub(r"[^A-Z]", "", en.upper())[:8].ljust(8, "X")
        if kind == "thai":
            p = None
            for e in chain[i["qid"]]:
                n = re.sub(r"^(จังหวัด)\s*", "", label(e, "th"))
                if n in prov:
                    p = n; break
            if not p:
                sp = (i["seed"].get("province") or "").strip()
                sp = re.sub(r"^(จังหวัด)\s*", "", sp)
                if sp in prov:
                    p = sp
            if not p:
                skipped.append({"title": i["title"], "reason": "province-not-found"}); continue
            nxt["TLM"] += 1
            rec = {"type": "thai_landmark", "code": f"TLM_{nxt['TLM']:03d}_{short}", "region": p, "adjacent_to": [p],
                   "hints": {"clue": ""},  # AGENT MUST FILL (Thai, 1 sentence, must not contain the place name)
                   "media_urls": {"photo": url}, "tags": ["thai-landmark", "landmark", "tourism", prov[p]["region"], "mode-radar", "mode-landmark"]}
        else:
            cen = cache_e.get(country_ids.get(i["qid"]) or "", {})
            c_en = label(cen, "en")
            country_alias = {
                "People's Republic of China": "China",
                "Turkey": "Türkiye",
                "Tibet": "China",
                "United States of America": "United States",
                "Russian Federation": "Russia",
                "South Korea": "South Korea",
                "Republic of Korea": "South Korea",
                "United Arab Emirates": "United Arab Emirates",
            }
            c_en = country_alias.get(c_en, c_en)
            sc = (i["seed"].get("country") or "").strip()
            if sc and (not c_en or norm(c_en) not in cont):
                c_en = country_alias.get(sc, sc)
            continent = cont.get(norm(c_en))
            if not c_en or not continent:
                skipped.append({"title": i["title"], "reason": f"country-or-continent-unknown:{c_en}"}); continue
            nxt["WLM"] += 1
            rec = {"type": "world_landmark", "code": f"WLM_{nxt['WLM']:03d}_{short}", "region": continent, "adjacent_to": [c_en],
                   "hints": {"country": c_en, "continent": continent},
                   "media_urls": {"photo": url}, "tags": ["world-landmark", "landmark", continent, "mode-landmark", "mode-radar"]}
        ok.append({**rec, **base})
        have.add(norm(en))
    write("place", ok, skipped)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["logos", "pictures", "places"])
    ap.add_argument("--seed", required=True)
    a = ap.parse_args()
    {"logos": do_logos, "pictures": do_pictures, "places": do_places}[a.mode](a)
