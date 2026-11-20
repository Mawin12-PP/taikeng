#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate LOGO / PICTURE / PLACE candidates before merging.

  python tools/expansion/validate_media_expansion.py logo    [--check-urls]
  python tools/expansion/validate_media_expansion.py picture [--check-urls]
  python tools/expansion/validate_media_expansion.py place   [--check-urls]

Reads data/expansion/<kind>_candidates.json. Exit 1 if any ERROR.
Key checks: required fields, duplicates (inside file + vs master), license present, image URL returns an image,
hint/clue filled AND does not leak the answer (name or alias), Thai name present, coordinates in range.
"""
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (https://github.com/trivia-game; dev@trivia.org)"}
PIC_CATS = {"Anime & Manga", "K-Pop & T-Pop Idols", "Thai Celebs & Artists", "Movies & Series",
            "Food & Snacks", "Animals & Viral Creatures", "Everyday Items"}
CONTINENTS = {"Asia", "Europe", "Africa", "North America", "South America", "Oceania"}
THAI = re.compile(r"[฀-๿]")


def norm(s):
    return re.sub(r"[\s\.,!?'\"()\[\]\-–—:;_&/]+", "", (s or "").lower())


def img_ok(url, retries=5):
    import time, urllib.error, random
    for a in range(retries):
        try:
            time.sleep(0.08)
            req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-256"})
            with urllib.request.urlopen(req, timeout=25) as r:
                ct = (r.headers.get("Content-Type") or "").lower()
                return r.status in (200, 206) and (ct.startswith("image/") or "svg" in ct)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait_time = int(e.headers.get("Retry-After", "3")) if e.headers and e.headers.get("Retry-After", "").isdigit() else 3
                time.sleep(max(wait_time, 2.0 * (a + 1)) + random.uniform(0.2, 0.8))
                continue
            return False
        except Exception:
            time.sleep(0.5)
    return False


def leaks(text, names):
    t = norm(text)
    return [n for n in names if len(norm(n)) >= 3 and norm(n) in t]


def main():
    kind = sys.argv[1]
    rows = json.load(open(os.path.join(ROOT, "data", "expansion", f"{kind}_candidates.json"), encoding="utf-8"))
    errs = []
    seen_id, seen_name = set(), set()
    master = {"logo": "Logo", "picture": "Picture", "place": "Geography"}[kind]
    m = json.load(open(os.path.join(ROOT, "data", f"{master}_MasterData.json"), encoding="utf-8"))
    if kind == "logo":
        m_ids = {x["id"] for x in m}; m_names = {norm(x["brand_name"]) for x in m}
    elif kind == "picture":
        m_ids = {x["image_id"] for x in m}; m_names = {norm(re.sub(r"\(.*?\)", "", x["answer_name"])) for x in m}
    else:
        m_ids = {x["code"] for x in m}; m_names = {norm(x["name_en"]) for x in m if x["type"] in ("thai_landmark", "world_landmark")}
    prov = {x["name_th"] for x in m if x.get("type") == "province"}
    url_cache_path = os.path.join(HERE, "cache", "media_urls.json")
    url_ok_map = {}
    if os.path.exists(url_cache_path):
        try:
            url_ok_map = json.load(open(url_cache_path, encoding="utf-8"))
        except Exception:
            pass
    if "--check-urls" in sys.argv:
        import concurrent.futures
        urls = {r.get("logo_url") or r.get("image_url") or (r.get("media_urls") or {}).get("photo") for r in rows}
        urls = [u for u in urls if u and u.startswith("https://") and u not in url_ok_map]
        if urls:
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                f_map = {ex.submit(img_ok, u): u for u in urls}
                for fut in concurrent.futures.as_completed(f_map):
                    url_ok_map[f_map[fut]] = fut.result()
            try:
                os.makedirs(os.path.dirname(url_cache_path), exist_ok=True)
                json.dump(url_ok_map, open(url_cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            except Exception:
                pass
    for r in rows:
        rid = r.get("id") or r.get("image_id") or r.get("code") or "?"
        nm = r.get("brand_name") or r.get("answer_name") or r.get("name_en") or "?"
        e = lambda msg: errs.append(f"{rid} {nm}: {msg}")  # noqa: E731
        if rid in m_ids or rid in seen_id: e("duplicate id")
        key = norm(re.sub(r"\(.*?\)", "", nm)) if kind == "picture" else norm(nm)
        if key in m_names or key in seen_name: e("duplicate name")
        seen_id.add(rid); seen_name.add(key)
        if not r.get("license"): e("missing license")
        url = r.get("logo_url") or r.get("image_url") or (r.get("media_urls") or {}).get("photo")
        if not url or not url.startswith("https://"): e("bad image url")
        elif "--check-urls" in sys.argv and not url_ok_map.get(url, False): e("image not reachable / not an image")
        if kind == "logo":
            if not r.get("category"): e("missing category")
            zc = r.get("zoom_config") or {}
            if not (1.5 <= zc.get("zoom_level", 0) <= 6 and 0 <= zc.get("focus_x", -1) <= 100 and 0 <= zc.get("focus_y", -1) <= 100): e("zoom_config out of range")
            if r.get("is_color_playable") and not r.get("color_palette"): e("playable but no palette")
        elif kind == "picture":
            if r.get("category") not in PIC_CATS: e("bad category")
            if not THAI.search(r.get("answer_name", "")): e("answer_name has no Thai name")
            h = (r.get("hint") or "").strip()
            if len(h) < 15: e("hint missing/too short")
            names = [x.strip() for x in (r.get("accept_aliases") or "").split(",") if x.strip()] + [re.sub(r"\(.*?\)", "", r.get("answer_name", "")).strip()]
            lk = leaks(h, names)
            if lk: e(f"hint leaks answer: {lk}")
            if not r.get("is_photo_verified"): e("is_photo_verified false")
        else:
            lat, lon = r.get("latitude"), r.get("longitude")
            if not (isinstance(lat, (int, float)) and isinstance(lon, (int, float)) and -90 <= lat <= 90 and -180 <= lon <= 180): e("bad coordinates")
            if not THAI.search(r.get("name_th", "")): e("name_th has no Thai text")
            if r["type"] == "thai_landmark":
                if r.get("region") not in prov: e("region is not a province")
                c = (r.get("hints") or {}).get("clue", "").strip()
                if len(c) < 15: e("clue missing/too short")
                lk = leaks(c, [r["name_th"], r["name_en"], re.sub(r"\(.*?\)", "", r["name_th"]).strip()])
                if lk: e(f"clue leaks name: {lk}")
            else:
                h = r.get("hints") or {}
                if r.get("region") not in CONTINENTS or h.get("continent") != r.get("region") or not h.get("country"): e("country/continent hints wrong")
    print(f"{kind}: rows={len(rows)} errors={len(errs)}")
    for x in errs[:100]: print("ERROR", x)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
