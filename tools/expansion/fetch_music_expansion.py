#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch NEW songs (iTunes + LRCLIB) and build 3 non-overlapping lyric sections per song
(easy = chorus, medium = verse, hard = bridge/verse2). Free APIs, no keys, resumable via cache.

Modes
  new       read artists_seed.tsv, find songs missing from Music_MasterData.json,
            write data/expansion/music_candidates.json (+ music_incomplete.json for <3 sections)
  backfill  for songs ALREADY in Music_MasterData.json, fetch missing lyrics from LRCLIB
            and write data/expansion/music_sections_backfill.json

Usage (run from repo root)
  python tools/expansion/fetch_music_expansion.py new --seed tools/expansion/artists_seed.tsv
  python tools/expansion/fetch_music_expansion.py backfill
Options: --limit-per-artist 40  --max-artists N  --out PATH

artists_seed.tsv columns (TAB separated, header row required):
  artist<TAB>genre<TAB>artist_type<TAB>vocal_gender<TAB>language<TAB>itunes_name(optional)
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from lyric_sections import segment, check_disjoint, clean_title, norm  # noqa: E402

MASTER = os.path.join(ROOT, "data", "Music_MasterData.json")
OUT_DIR = os.path.join(ROOT, "data", "expansion")
CACHE_DIR = os.path.join(HERE, "cache")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (personal trivia game; contact: repo owner)"}
GENRES = {"thai-rock", "indy", "t-pop", "isan", "luk-thung", "phua-cheewit", "hip-hop", "rock", "k-pop", "western"}
SKIP_TITLE = re.compile(r"\b(instrumental|karaoke|remix|live|acoustic ver|demo|inst\.?|off vocal|cover|tribute|sped up|slowed)\b|คาราโอเกะ|ไลฟ์", re.I)


def era_of(y: int) -> str:
    return "80s" if y < 1990 else "90s" if y < 2000 else "2000s" if y < 2010 else "2010s" if y < 2020 else "2020s"


class Cache:
    def __init__(self, name):
        self.path = os.path.join(CACHE_DIR, name)
        os.makedirs(CACHE_DIR, exist_ok=True)
        try:
            self.d = json.load(open(self.path, encoding="utf-8"))
        except Exception:
            self.d = {}

    def save(self):
        json.dump(self.d, open(self.path, "w", encoding="utf-8"), ensure_ascii=False)


_last = {"itunes": 0.0, "lrclib": 0.0}
GAP = {"itunes": 3.3, "lrclib": 0.4}  # iTunes Search allows ~20 calls/min per IP


def http_json(kind, url, retries=3):
    for a in range(retries):
        wait = GAP[kind] - (time.time() - _last[kind])
        if wait > 0:
            time.sleep(wait)
        _last[kind] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(10 * (a + 1) if e.code in (403, 429, 503) else 2)
        except Exception:
            time.sleep(2 * (a + 1))
    return None


def itunes_artist_songs(cache: Cache, name: str, limit: int):
    key = f"{name}|{limit}"
    if key in cache.d and isinstance(cache.d[key], list):
        return cache.d[key]
    q = urllib.parse.urlencode({"term": name, "entity": "song", "attribute": "artistTerm", "country": "TH", "limit": min(limit * 3, 200)})
    res = http_json("itunes", "https://itunes.apple.com/search?" + q)
    rows = (res or {}).get("results", [])
    if res is not None:
        cache.d[key] = rows
        cache.save()
    return rows


def lrclib_lyrics(cache: Cache, artist: str, title: str):
    key = f"{artist} - {title}"
    if key in cache.d:
        v = cache.d[key]
        return v if (isinstance(v, dict) and 'lyrics' in v) else {'lyrics': v.get('plainLyrics', '') if isinstance(v, dict) else (v if isinstance(v, str) else '')}
    t = clean_title(title)
    txt = None
    got = http_json("lrclib", f"https://lrclib.net/api/get?artist_name={urllib.parse.quote(artist)}&track_name={urllib.parse.quote(t)}")
    if got and got.get("plainLyrics"):
        txt = got["plainLyrics"]
    else:
        res = http_json("lrclib", f"https://lrclib.net/api/search?q={urllib.parse.quote(artist + ' ' + t)}") or []
        for it in res if isinstance(res, list) else []:
            same = norm(clean_title(it.get("trackName", ""))) == norm(t)
            if same and it.get("plainLyrics") and len(it["plainLyrics"]) > 60:
                txt = it["plainLyrics"]
                break
    cache.d[key] = {"lyrics": txt or ""}
    cache.save()
    return cache.d[key]


def load_master():
    return json.load(open(MASTER, encoding="utf-8"))


def mode_new(a):
    master = load_master()
    have_ids = {r["track_id"] for r in master}
    have_keys = {norm(r["artist"]) + "|" + norm(clean_title(r["title"])) for r in master}
    itc, lrc = Cache("itunes.json"), Cache("lrclib.json")
    seeds = list(csv.DictReader(open(a.seed, encoding="utf-8-sig"), delimiter="\t"))
    if a.max_artists:
        seeds = seeds[: a.max_artists]
    ok, partial, skipped = [], [], {"dup": 0, "junk": 0, "nopreview": 0, "noartistmatch": 0, "nolyrics": 0}
    for si, s in enumerate(seeds, 1):
        artist = s["artist"].strip()
        qname = (s.get("itunes_name") or artist).strip()
        genre = s["genre"].strip()
        if genre not in GENRES:
            print(f"[warn] bad genre {genre!r} for {artist}; allowed {sorted(GENRES)}")
            continue
        rows = itunes_artist_songs(itc, qname, a.limit_per_artist)
        by_title = {}
        for r in rows:
            if r.get("kind") != "song" or not r.get("trackName"):
                continue
            if norm(qname) not in norm(r.get("artistName", "")):
                skipped["noartistmatch"] += 1
                continue
            if SKIP_TITLE.search(r["trackName"]):
                skipped["junk"] += 1
                continue
            if not r.get("previewUrl"):
                skipped["nopreview"] += 1
                continue
            k = norm(clean_title(r["trackName"]))
            prev = by_title.get(k)
            # same song on several albums: keep the earliest release (original, not a compilation)
            if not prev or r.get("releaseDate", "9") < prev.get("releaseDate", "9"):
                by_title[k] = r
        n_art = 0
        for k, r in by_title.items():
            if n_art >= a.limit_per_artist:
                break
            tid = f"itunes_{r['trackId']}"
            if tid in have_ids or norm(artist) + "|" + k in have_keys or norm(qname) + "|" + k in have_keys:
                skipped["dup"] += 1
                continue
            lyr = lrclib_lyrics(lrc, r["artistName"], r["trackName"])["lyrics"]
            if not lyr:
                skipped["nolyrics"] += 1
                continue
            sec = segment(lyr, r["trackName"])
            if check_disjoint(sec):
                continue
            levels = {x: sec[x] for x in ("easy", "medium", "hard")}
            year = int(r["releaseDate"][:4])
            got = sum(1 for v in levels.values() if v)
            rec = {
                "track_id": tid,
                "artist": artist,
                "title": clean_title(r["trackName"]),
                "raw_title": r["trackName"],
                "release_year": year,
                "fame_tier": "popular",  # agent re-rates: mega-hit | popular
                "genre": genre,
                "artist_type": s["artist_type"].strip(),
                "vocal_gender": s["vocal_gender"].strip(),
                "language": s["language"].strip(),
                "audio_preview_url": r["previewUrl"],
                "cover_image_url": r.get("artworkUrl100", "").replace("100x100bb", "600x600bb"),
                "era_tag": era_of(year),
                "lyrics_status": "available",
                "lyrics_source": "lrclib",
                "is_verified": levels["easy"] is not None,
                "lyrics_hook": "\n".join(levels["easy"]["lines"]) if levels["easy"] else "",
                "translated_lyrics": "",
                "lyric_sections": levels,
                "lyrics_cache_key": f"{r['artistName']} - {r['trackName']}",
                "sections_complete": got == 3,
                "stem_status": "dsp-ready",
                "tags": [genre, s["artist_type"].strip(), f"lang-{s['language'].strip()}", era_of(year), "lyric-sections"],
            }
            (ok if got == 3 else partial).append(rec)
            n_art += 1
        print(f"[{si}/{len(seeds)}] {artist}: +{n_art} (ok={len(ok)} partial={len(partial)})", flush=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    out = a.out or os.path.join(OUT_DIR, "music_candidates.json")
    json.dump(ok, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(partial, open(os.path.join(os.path.dirname(out), "music_incomplete.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE", {"complete": len(ok), "incomplete": len(partial), **skipped}, "->", out)


def mode_backfill(a):
    master = load_master()
    lrc = Cache("lrclib.json")
    legacy = os.path.join(ROOT, "tools", "lrclib_lyrics_cache.json")
    if os.path.exists(legacy):  # reuse the 1500+ lyrics already downloaded
        for k, v in json.load(open(legacy, encoding="utf-8")).items():
            lrc.d.setdefault(k, v if isinstance(v, dict) else {"lyrics": ""})
    out, n = {}, [0, 0, 0]
    for i, r in enumerate(master, 1):
        key = f"{r['artist']} - {r['title']}"
        lyr = lrc.d.get(key, {}).get("lyrics") or (lrclib_lyrics(lrc, r["artist"], r["title"])["lyrics"] if key not in lrc.d else "")
        if not lyr:
            n[2] += 1
            continue
        s = segment(lyr, r["title"], r.get("lyrics_hook"))
        if check_disjoint(s):
            continue
        got = sum(1 for k in ("easy", "medium", "hard") if s[k])
        n[0 if got == 3 else 1] += 1
        if got >= 2:
            out[r["track_id"]] = {k: s[k] for k in ("easy", "medium", "hard")}
        if i % 25 == 0:
            print(f"[{i}/{len(master)}] sections={len(out)}", flush=True)
    lrc.save()
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = a.out or os.path.join(OUT_DIR, "music_sections_backfill.json")
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"DONE 3-levels={n[0]} 2-levels={n[1]} no-lyrics={n[2]} -> {dst}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["new", "backfill"])
    ap.add_argument("--seed", default=os.path.join(HERE, "artists_seed.tsv"))
    ap.add_argument("--limit-per-artist", type=int, default=40)
    ap.add_argument("--max-artists", type=int, default=0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    (mode_new if args.mode == "new" else mode_backfill)(args)
