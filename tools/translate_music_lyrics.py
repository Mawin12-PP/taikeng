#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
High-Speed Automated Music Lyrics Line-by-Line Translation Engine
Standards:
  1. Cross-Translate Mode: ONLY Thai (lang-th) and English (lang-en) songs.
     Korean songs (lang-kr) are excluded from mode-cross-translate and translated_lyrics.
  2. Standard Audio Guessing Game (mode-classic-audio):
     Plays the standard 30s audio preview directly; added to all 1,260 tracks.
  3. Uses Google Translate clients5 API (Free & Highly Reliable)
  4. Bundles Hook + Title in 1 request per song + caches artist translations
  5. Non-spoiling masking for artist names and song titles ([___]).
  6. Parallel processing with ThreadPoolExecutor (max_workers=5).
  7. Syncs output to Music_MasterData.json and Music_MasterData.xlsx.
"""

import os
import sys
import json
import re
import time
import requests
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
DATA_XLSX = os.path.join(REPO_ROOT, "data", "Music_MasterData.xlsx")
CACHE_FILE = os.path.join(REPO_ROOT, "tools", "lyrics_translation_cache.json")

STOP_WORDS_EN = {
    "the", "and", "for", "you", "she", "he", "we", "they", "are", "was",
    "were", "have", "had", "not", "can", "will", "but", "all", "one", "out",
    "up", "down", "now", "it", "in", "on", "at", "to", "of", "is", "a", "an",
    "my", "me", "your", "his", "her", "our", "their", "this", "that"
}

STOP_WORDS_TH = {
    "และ", "หรือ", "ที่", "ใน", "มี", "เป็น", "ได้", "ไป", "มา", "จะ",
    "ให้", "ก็", "มัน", "นี้", "นั้น", "ฉัน", "เธอ", "เรา", "เขา", "คุณ",
    "ของ", "กับ", "ทำ", "อยู่", "คน", "ใจ", "ความ"
}

ARTIST_CACHE: Dict[str, str] = {}


def clean_song_title(title: str) -> str:
    """Removes trailing bracketed/parenthetical metadata from titles."""
    t = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()
    return t if t else title


def translate_text_clients5(text: str, sl: str, tl: str, max_retries: int = 3) -> str:
    """Queries Google Translate clients5 API endpoint with retry."""
    if not text.strip():
        return ""
    url = "https://clients5.google.com/translate_a/t"
    params = {"client": "dict-chrome-ex", "sl": sl, "tl": tl, "q": text}
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}

    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list) and len(data) > 0:
                    return str(data[0])
            time.sleep(0.2 * (attempt + 1))
        except Exception:
            time.sleep(0.2 * (attempt + 1))

    return ""


def get_translated_artist(artist: str) -> str:
    """Translates artist name once and caches result."""
    if artist in ARTIST_CACHE:
        return ARTIST_CACHE[artist]
    if any("\u0e00" <= c <= "\u0e7f" for c in artist):
        t_art = translate_text_clients5(artist, "th", "en").strip()
        ARTIST_CACHE[artist] = t_art
        return t_art
    ARTIST_CACHE[artist] = ""
    return ""


def mask_title_and_artist(
    translated_lines: list,
    title: str,
    artist: str,
    translated_title: str
) -> str:
    """
    Masks occurrences of song title and artist name in the translated lyrics
    to prevent spoiling in the Cross-Translate game mode.
    """
    text = " / ".join(translated_lines)
    clean_tit = clean_song_title(title)

    # 1. Exact artist name (case-insensitive)
    if len(artist) >= 3:
        if re.search(r"^[A-Za-z0-9\s\.\-\']+$", artist):
            pattern = re.compile(r"\b" + re.escape(artist) + r"\b", re.IGNORECASE)
        else:
            pattern = re.compile(re.escape(artist), re.IGNORECASE)
        text = pattern.sub("[___]", text)

    # 2. Translated artist name if Thai
    t_art = get_translated_artist(artist)
    if t_art and len(t_art) >= 4 and t_art.lower() not in STOP_WORDS_EN:
        pattern = re.compile(r"\b" + re.escape(t_art) + r"\b", re.IGNORECASE)
        text = pattern.sub("[___]", text)

    # 3. Exact clean title (case-insensitive)
    if len(clean_tit) >= 3 and clean_tit.lower() not in STOP_WORDS_EN and clean_tit not in STOP_WORDS_TH:
        if re.search(r"^[A-Za-z0-9\s\.\-\']+$", clean_tit):
            pattern = re.compile(r"\b" + re.escape(clean_tit) + r"\b", re.IGNORECASE)
        else:
            pattern = re.compile(re.escape(clean_tit), re.IGNORECASE)
        text = pattern.sub("[___]", text)

    # 4. Translated title
    if translated_title:
        t_tit = re.sub(r"[\.\,\?\!\;]+$", "", translated_title).strip()
        if re.search(r"^[A-Za-z0-9\s\.\-\']+$", t_tit):
            if len(t_tit) >= 3 and t_tit.lower() not in STOP_WORDS_EN:
                pattern = re.compile(r"\b" + re.escape(t_tit) + r"\b", re.IGNORECASE)
                text = pattern.sub("[___]", text)
        else:
            if len(t_tit) >= 3 and t_tit not in STOP_WORDS_TH:
                pattern = re.compile(re.escape(t_tit), re.IGNORECASE)
                text = pattern.sub("[___]", text)

    # 5. Clean up multiple [___] or excessive whitespace
    text = re.sub(r"(\[___\]\s*)+", "[___] ", text).strip()
    text = re.sub(r"\s*\[___\]\s*", " [___] ", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s*/\s*", " / ", text)

    # Ensure no leading/trailing slashes
    text = text.strip("/ ")
    return text


def process_track(track: Dict[str, Any], cache: Dict[str, str]) -> Dict[str, Any]:
    tid = track.get("track_id", "")
    art = track.get("artist", "")
    tit = track.get("title", "")
    lang = track.get("language", "lang-th")
    hook = track.get("lyrics_hook", "")

    cache_key = f"{art}::{tit}::{hook}"
    if cache_key in cache:
        return {"track_id": tid, "translated": cache[cache_key]}

    sl, tl = ("th", "en") if lang == "lang-th" else ("en", "th")
    clean_tit = clean_song_title(tit)

    lines = [l.strip() for l in hook.split("/") if l.strip()]
    bundle_text = "\n".join(lines) + f"\n===TITLE===\n{clean_tit}"

    raw_response = translate_text_clients5(bundle_text, sl, tl)

    trans_lines = []
    trans_title = ""

    if "===TITLE===" in raw_response:
        parts = raw_response.split("===TITLE===")
        lyrics_part = parts[0].strip()
        trans_title = parts[1].strip()
        trans_lines = [l.strip() for l in lyrics_part.split("\n") if l.strip()]
    elif "===ทรานส์===" in raw_response or "===ชื่อ===" in raw_response:
        # Sometimes google translates the delimiter
        parts = re.split(r"===[^=]+===", raw_response)
        lyrics_part = parts[0].strip()
        if len(parts) > 1:
            trans_title = parts[1].strip()
        trans_lines = [l.strip() for l in lyrics_part.split("\n") if l.strip()]
    else:
        # Fallback
        trans_lines = [l.strip() for l in raw_response.split("\n") if l.strip()]

    final_masked = mask_title_and_artist(trans_lines, tit, art, trans_title)
    return {"track_id": tid, "cache_key": cache_key, "translated": final_masked}


def main():
    if not os.path.exists(DATA_JSON):
        print(f"Error: {DATA_JSON} not found.")
        return

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    # Load cache
    cache: Dict[str, str] = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}

    print(f"Loaded {len(cache)} existing cached translations.")

    # 1. Update tags for ALL 1,260 tracks:
    #    - Add 'mode-classic-audio' (เกมทายเพลงธรรมดา: ฟังเสียงปกติแล้วตอบ)
    #    - For lang-kr tracks: REMOVE 'mode-cross-translate', set translated_lyrics = None
    for t in tracks:
        tags = t.get("tags", [])
        if "mode-classic-audio" not in tags:
            tags.append("mode-classic-audio")

        lang = t.get("language")
        if lang == "lang-kr":
            if "mode-cross-translate" in tags:
                tags.remove("mode-cross-translate")
            t["translated_lyrics"] = None

            # Clean How You Like That artifact if present
            if t.get("artist") == "BLACKPINK" and t.get("title") == "How You Like That":
                hook = t.get("lyrics_hook", "")
                if "^" in hook:
                    hook = re.sub(r"\^[^\/]+", "", hook)
                    hook = re.sub(r"\s*/\s*", " / ", hook).strip()
                    t["lyrics_hook"] = hook
                    t["missing_word"] = "무너졌어"
                    t["blank_sentence"] = "BLACKPINK in your area / 보란 듯이 [___] / 바닥을 뚫고 저 지하จนถึง / 옷 끝자락 잡겠다고".replace("지하จนถึง", "지하까지")

        t["tags"] = tags

    # 2. Target tracks for Cross-Translate: ONLY Thai (lang-th) and English (lang-en)
    target_tracks = [
        t for t in tracks
        if t.get("lyrics_hook") and t.get("language") in ["lang-th", "lang-en"]
    ]
    print(f"Target tracks for Cross-Translate (Thai & English only): {len(target_tracks)} tracks")

    # Run in parallel with ThreadPoolExecutor (max_workers=5)
    results_map = {}
    total = len(target_tracks)
    completed = 0

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(process_track, t, cache): t for t in target_tracks}
        for future in as_completed(futures):
            res = future.result()
            tid = res["track_id"]
            trans = res["translated"]
            results_map[tid] = trans
            if "cache_key" in res and trans:
                cache[res["cache_key"]] = trans

            completed += 1
            if completed % 100 == 0 or completed == total:
                print(f"Progress: [{completed}/{total}] ({completed / total * 100:.1f}%) processed.")
                with open(CACHE_FILE, "w", encoding="utf-8") as cf:
                    json.dump(cache, cf, ensure_ascii=False, indent=2)

    with open(CACHE_FILE, "w", encoding="utf-8") as cf:
        json.dump(cache, cf, ensure_ascii=False, indent=2)

    # Apply back to tracks list
    updated_count = 0
    for t in tracks:
        tid = t.get("track_id")
        if tid in results_map and results_map[tid]:
            t["translated_lyrics"] = results_map[tid]
            if "mode-cross-translate" not in t["tags"]:
                t["tags"].append("mode-cross-translate")
            updated_count += 1

    print(f"\nSuccessfully updated all {updated_count} Thai/English tracks for Cross-Translate!")

    # Verify counts
    cross_count = sum(1 for t in tracks if "mode-cross-translate" in t.get("tags", []))
    classic_count = sum(1 for t in tracks if "mode-classic-audio" in t.get("tags", []))
    print(f"Summary Verification:")
    print(f"  - mode-classic-audio (เกมทายเพลงธรรมดา): {classic_count} / {len(tracks)} tracks")
    print(f"  - mode-cross-translate (เฉพาะ TH & EN): {cross_count} tracks")

    # Save to JSON
    with open(DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)
    print(f"Saved updated JSON to {DATA_JSON}")

    # Save to Excel
    import pandas as pd
    df = pd.DataFrame(tracks)
    if "tags" in df.columns:
        df["tags"] = df["tags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df.to_excel(DATA_XLSX, index=False, engine="openpyxl")
    print(f"Saved updated Excel to {DATA_XLSX}")


if __name__ == "__main__":
    main()
