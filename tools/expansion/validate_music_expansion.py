#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate expansion output BEFORE it is merged into the game.

  python tools/expansion/validate_music_expansion.py [data/expansion/music_candidates.json] [--check-urls]

Checks (exit code 1 if any ERROR):
  * required fields + allowed enum values
  * duplicate track_id / duplicate artist+title (inside file and vs Music_MasterData.json)
  * easy / medium / hard exist, each 1..4 lines, and share NO line (fuzzy overlap)
  * every section line really exists in the cached LRCLIB lyrics (zero hallucination)
  * lyrics_hook == easy lines; translated_lyrics line count matches easy (when filled)
  * audio_preview_url / cover_image_url return HTTP 200 (with --check-urls)
"""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from lyric_sections import check_disjoint, clean_title, norm  # noqa: E402

GENRES = {"thai-rock", "indy", "t-pop", "isan", "luk-thung", "phua-cheewit", "hip-hop", "rock", "k-pop", "western"}
TYPES = {"solo", "band", "duo", "group"}
VOCALS = {"male-vocal", "female-vocal", "mixed"}
LANGS = {"th", "en", "kr"}
FAME = {"mega-hit", "popular"}
ERAS = {"80s", "90s", "2000s", "2010s", "2020s"}
REQ = ["track_id", "artist", "title", "release_year", "fame_tier", "genre", "artist_type", "vocal_gender", "language",
       "audio_preview_url", "cover_image_url", "era_tag", "lyric_sections"]


def head_ok(url):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-64"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status in (200, 206)
    except Exception:
        return False


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else os.path.join(ROOT, "data", "expansion", "music_candidates.json")
    rows = json.load(open(path, encoding="utf-8"))
    master = json.load(open(os.path.join(ROOT, "data", "Music_MasterData.json"), encoding="utf-8"))
    cache = {}
    for p in (os.path.join(HERE, "cache", "lrclib.json"), os.path.join(ROOT, "tools", "lrclib_lyrics_cache.json")):
        if os.path.exists(p):
            cache.update(json.load(open(p, encoding="utf-8")))
    full = {k: norm(v.get("lyrics") or v.get("plainLyrics") or "") for k, v in cache.items() if isinstance(v, dict)}
    ids = {r["track_id"] for r in master}
    keys = {norm(r["artist"]) + "|" + norm(clean_title(r["title"])) for r in master}
    errs, warns = [], []
    seen_id, seen_key = set(), set()
    url_status = {}
    if "--check-urls" in sys.argv:
        import concurrent.futures
        urls_to_check = set()
        for r in rows:
            for f in ("audio_preview_url", "cover_image_url"):
                u = r.get(f)
                if u: urls_to_check.add(u)
        print(f"Checking {len(urls_to_check)} unique URLs in parallel...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=40) as ex:
            f_map = {ex.submit(head_ok, u): u for u in urls_to_check}
            for fut in concurrent.futures.as_completed(f_map):
                u = f_map[fut]
                try:
                    url_status[u] = fut.result()
                except Exception:
                    url_status[u] = False
    for r in rows:
        tid = r.get("track_id", "?")
        e = lambda m: errs.append(f"{tid} {r.get('artist')} - {r.get('title')}: {m}")  # noqa: E731
        for f in REQ:
            if r.get(f) in (None, ""):
                e(f"missing {f}")
        if r.get("genre") not in GENRES: e(f"genre {r.get('genre')!r}")
        if r.get("artist_type") not in TYPES: e(f"artist_type {r.get('artist_type')!r}")
        if r.get("vocal_gender") not in VOCALS: e(f"vocal_gender {r.get('vocal_gender')!r}")
        if r.get("language") not in LANGS: e(f"language {r.get('language')!r}")
        if r.get("fame_tier") not in FAME: e(f"fame_tier {r.get('fame_tier')!r}")
        if r.get("era_tag") not in ERAS: e(f"era_tag {r.get('era_tag')!r}")
        y = r.get("release_year")
        if not isinstance(y, int) or not 1970 <= y <= 2026: e(f"release_year {y!r}")
        if tid in ids or tid in seen_id: e("duplicate track_id")
        k = norm(r.get("artist", "")) + "|" + norm(clean_title(r.get("title", "")))
        if k in keys or k in seen_key: e("duplicate artist+title")
        seen_id.add(tid); seen_key.add(k)
        sec = r.get("lyric_sections") or {}
        for lv in ("easy", "medium", "hard"):
            if not sec.get(lv):
                e(f"section {lv} missing")
        d = check_disjoint(sec)
        if d: e(d)
        src = full.get(r.get("lyrics_cache_key", "")) or full.get(f"{r.get('artist')} - {r.get('raw_title') or r.get('title')}") or full.get(f"{r.get('artist')} - {r.get('title')}")
        for lv in ("easy", "medium", "hard"):
            for l in (sec.get(lv) or {}).get("lines", []):
                if src is None:
                    warns.append(f"{tid}: no cached lyrics to verify {lv}")
                    break
                if norm(l) not in src:
                    e(f"{lv} line not found in source lyrics: {l!r}")
        easy = (sec.get("easy") or {}).get("lines", [])
        if easy and r.get("lyrics_hook") != "\n".join(easy): e("lyrics_hook != easy lines")
        tr = (r.get("translated_lyrics") or "").strip()
        if tr and r.get("language") != "kr" and len(tr.split("\n")) != len(easy): e("translated_lyrics line count != easy line count")
        if not tr and r.get("language") in ("th", "en"): warns.append(f"{tid}: translated_lyrics empty")
        if "--check-urls" in sys.argv:
            for f in ("audio_preview_url", "cover_image_url"):
                if r.get(f) and not url_status.get(r[f], False): e(f"{f} not reachable")
    print(f"rows={len(rows)} errors={len(errs)} warnings={len(warns)}")
    for m in errs[:80]: print("ERROR", m)
    for m in warns[:20]: print("warn ", m)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
