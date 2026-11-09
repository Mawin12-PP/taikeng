#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline: build lyric_sections for existing tracks from tools/lrclib_lyrics_cache.json. No network."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from lyric_sections import segment, check_disjoint  # noqa: E402

data = json.load(open(os.path.join(ROOT, "data", "Music_MasterData.json"), encoding="utf-8"))
cache = json.load(open(os.path.join(ROOT, "tools", "lrclib_lyrics_cache.json"), encoding="utf-8"))
out = {}
n3 = n2 = n1 = n0 = 0
for r in data:
    c = cache.get(f"{r['artist']} - {r['title']}") or {}
    if not c.get("lyrics"):
        n0 += 1
        continue
    s = segment(c["lyrics"], r["title"], r.get("lyrics_hook"))
    err = check_disjoint(s)
    if err:
        print("SKIP", r["track_id"], err)
        continue
    got = sum(1 for k in ("easy", "medium", "hard") if s[k])
    n3 += got == 3
    n2 += got == 2
    n1 += got == 1
    n0 += got == 0
    if got >= 2:
        out[r["track_id"]] = {k: s[k] for k in ("easy", "medium", "hard")}
dst = os.path.join(ROOT, "data", "expansion")
os.makedirs(dst, exist_ok=True)
json.dump(out, open(os.path.join(dst, "music_sections_backfill.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"tracks={len(data)} 3-levels={n3} 2-levels={n2} 1-level={n1} none={n0} written={len(out)}")
