#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
High-Speed Concurrent Pipeline: Refine True Chorus / Catchy Hooks & Cross-Translations
1. Uses Chorus Repetition & Frequency Analysis to detect the genuine, iconic hook.
2. Replaces verse/intro slices with the true repeating chorus.
3. Updates translated_lyrics with masked title keyword for Cross-Translate mode.
4. Multi-threaded with strict socket timeout so it never hangs.
5. Syncs Music_MasterData.json and Music_MasterData.xlsx.
"""

import os
import sys
import json
import re
import socket
import urllib.request
import urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

# Set global socket timeout to 5 seconds
socket.setdefaulttimeout(5)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
DATA_XLSX = os.path.join(REPO_ROOT, "data", "Music_MasterData.xlsx")
LRCLIB_CACHE_FILE = os.path.join(REPO_ROOT, "tools", "lrclib_lyrics_cache.json")

LRCLIB_HEADERS = {'User-Agent': 'MusicTriviaApp/2.0 (lead-data-engineer@trivia-backend.com)'}

def clean_title(title: str) -> str:
    return re.sub(r'\s*[\(\[].*?[\)\]]', '', title).strip()

def get_full_lyrics(artist: str, title: str, cache: dict):
    key = f"{artist} - {title}"
    if key in cache:
        item = cache[key]
        if isinstance(item, dict):
            raw = item.get("plainLyrics") or item.get("syncedLyrics") or item.get("lyrics")
            if raw and len(raw.strip()) > 30:
                return raw, False
        elif isinstance(item, str) and len(item.strip()) > 30:
            return item, False

    clean_t = clean_title(title)
    clean_a = clean_title(artist)
    queries = [f"{clean_a} {clean_t}", clean_t]
    for q in queries:
        url = f"https://lrclib.net/api/search?q={urllib.parse.quote(q)}"
        try:
            req = urllib.request.Request(url, headers=LRCLIB_HEADERS)
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                for r in data:
                    raw = r.get('plainLyrics') or r.get('syncedLyrics')
                    if raw and len(raw.strip()) > 30:
                        cache[key] = {"plainLyrics": raw}
                        return raw, True
        except Exception:
            pass
    return None, False

def extract_true_chorus(full_lyrics: str, title: str, current_hook: str):
    if not full_lyrics:
        return None
    clean = re.sub(r'\[\d+:\d+\.\d+\]', '', full_lyrics)
    raw_lines = [l.strip() for l in clean.splitlines() if l.strip() and not l.strip().startswith('[')]
    if len(raw_lines) < 4:
        return None

    norm_lines = [re.sub(r'[^\w\s\u0e00-\u0e7f]', '', l).strip().lower() for l in raw_lines]

    candidates = []
    # Test block sizes 4, 3, 5
    for n in [4, 3, 5]:
        counts = Counter()
        first_seen = {}
        for i in range(len(norm_lines) - n + 1):
            block = tuple(norm_lines[i:i+n])
            if any(len(line) < 3 for line in block):
                continue
            if len(set(block)) == 1 and len(block[0]) < 8:
                continue
            counts[block] += 1
            if block not in first_seen:
                first_seen[block] = raw_lines[i:i+n]

        for block, cnt in counts.items():
            if cnt >= 2:
                original_lines = first_seen[block]
                text = "\n".join(original_lines)
                clean_t = clean_title(title).lower()
                has_title = any(clean_t in l.lower() for l in original_lines) if len(clean_t) >= 3 else False
                score = cnt * 20 + (30 if has_title else 0) + (10 if n == 4 else 0)
                candidates.append((score, cnt, text))

    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0], reverse=True)
    best_score, best_cnt, best_text = candidates[0]

    # Check if current_hook already matches or is part of best_text
    curr_norm = re.sub(r'[^\w\s\u0e00-\u0e7f]', '', current_hook).strip().lower()
    best_norm = re.sub(r'[^\w\s\u0e00-\u0e7f]', '', best_text).strip().lower()

    if curr_norm in best_norm or best_norm in curr_norm:
        return None # Already matches

    return best_text

def translate_to_english(thai_text: str, title: str) -> str:
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=en&dt=t&q={urllib.parse.quote(thai_text)}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            translated = ''.join([item[0] for item in data[0] if item[0]])
            clean_t = clean_title(title)
            if len(clean_t) >= 3:
                translated = re.sub(re.escape(clean_t), '[___]', translated, flags=re.IGNORECASE)
            return translated.strip()
    except Exception:
        return None

def process_single_track(item, cache):
    idx, t = item
    art = t.get("artist", "")
    tit = t.get("title", "")
    curr_hook = t.get("lyrics_hook", "")
    lang = t.get("language", "")

    full_lyrics, is_new = get_full_lyrics(art, tit, cache)
    if not full_lyrics:
        return idx, False, None, None

    true_chorus = extract_true_chorus(full_lyrics, tit, curr_hook)
    if not true_chorus:
        return idx, False, None, None

    new_trans = None
    if lang in ["lang-th", "lang-en", "th", "en"]:
        new_trans = translate_to_english(true_chorus, tit)

    return idx, True, true_chorus, new_trans

def main():
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    cache = {}
    if os.path.exists(LRCLIB_CACHE_FILE):
        try:
            with open(LRCLIB_CACHE_FILE, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}

    print(f"🎵 Auditing chorus hooks for {len(tracks)} tracks concurrently (8 workers)...")

    updated_count = 0
    items = list(enumerate(tracks))

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(process_single_track, item, cache): item[0] for item in items}
        for future in as_completed(futures):
            idx, changed, true_chorus, new_trans = future.result()
            if changed:
                t = tracks[idx]
                t["lyrics_hook"] = true_chorus
                if new_trans:
                    t["translated_lyrics"] = new_trans
                    if "mode-cross-translate" not in t.get("tags", []):
                        t["tags"].append("mode-cross-translate")
                updated_count += 1
                if updated_count % 10 == 0:
                    print(f"  ✨ Refined {updated_count} hooks... (latest: {t['artist']} - {t['title']})")

    # Save cache
    with open(LRCLIB_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

    # Save dataset
    with open(DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)

    df = pd.DataFrame(tracks)
    if "tags" in df.columns:
        df["tags"] = df["tags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df.to_excel(DATA_XLSX, index=False, engine="openpyxl")

    print(f"\n🎉 Chorus Refinement Complete! Updated {updated_count} songs with genuine repeating hooks.")

if __name__ == "__main__":
    main()
