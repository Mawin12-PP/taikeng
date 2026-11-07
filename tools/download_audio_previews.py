#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download Audio Previews Pipeline
Downloads 30-second audio previews locally to assets/audio/previews/{track_id}.mp3
so they NEVER expire (replaces temporary signed Deezer URLs with permanent local audio).
"""

import os
import sys
import json
import re
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
DATA_XLSX = os.path.join(REPO_ROOT, "data", "Music_MasterData.xlsx")
AUDIO_DIR = os.path.join(REPO_ROOT, "assets", "audio", "previews")

os.makedirs(AUDIO_DIR, exist_ok=True)

ARTIST_ALIASES = {
    "F.HERO": ["ฟักกลิ้ง ฮีโร่", "F.HERO"],
    "Joey Boy": ["โจอี้ บอย", "Joey Boy"],
    "โจอี้ บอย": ["Joey Boy", "โจอี้ บอย"],
    "ทาทา ยัง": ["Tata Young", "ทาทา ยัง"],
    "เบิร์ด ธงไชย": ["Bird Thongchai", "เบิร์ด ธงไชย"],
    "แจ๊ส สปุ๊กนิค": ["JSPKK", "แจ๊ส สปุ๊กนิค"],
    "ไอซ์ พาริส & แพรวา": ["Ice Paris", "แพรวา ณิชาภัทร"],
    "อูน The Sharn": ["อูน", "The Sharn"],
    "SPRITE x GUYGEEGEE": ["SPRITE", "GUYGEEGEE"],
    "ปรีชา ปัดภัย": ["ปรีชา ปัดภัย"],
}


def clean_title(title: str) -> str:
    # Remove parenthetical additions like (Feat. ...), [MUTELU], etc.
    return re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()


def fetch_deezer_preview(artist: str, title: str):
    c_tit = clean_title(title)
    queries = [
        f"{artist} {c_tit}",
        f"{artist} {title}",
        c_tit,
    ]

    # Add artist aliases
    for k, aliases in ARTIST_ALIASES.items():
        if k.lower() in artist.lower():
            for alias in aliases:
                queries.insert(0, f"{alias} {c_tit}")
            break

    for q in queries:
        url = f"https://api.deezer.com/search?q={urllib.parse.quote(q)}&limit=5"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/7.64.1"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for item in data.get("data", []):
                    preview = item.get("preview")
                    if preview:
                        return preview, item.get("title"), item.get("artist", {}).get("name")
        except Exception:
            pass

    return None, None, None


def download_track(track):
    tid = track.get("track_id")
    art = track.get("artist", "")
    tit = track.get("title", "")
    out_path = os.path.join(AUDIO_DIR, f"{tid}.mp3")

    # If already downloaded and valid size (>50KB), keep it
    if os.path.exists(out_path) and os.path.getsize(out_path) > 50000:
        return {"track_id": tid, "status": "ALREADY_DOWNLOADED", "artist": art, "title": tit}

    # Fetch fresh preview
    preview_url, f_tit, f_art = fetch_deezer_preview(art, tit)
    if not preview_url:
        return {"track_id": tid, "status": "NOT_FOUND", "artist": art, "title": tit}

    try:
        # Download MP3
        req = urllib.request.Request(preview_url, headers={"User-Agent": "curl/7.64.1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read()
            if len(content) < 10000:
                return {"track_id": tid, "status": "FAILED_SIZE", "artist": art, "title": tit}
            with open(out_path, "wb") as f:
                f.write(content)
        return {"track_id": tid, "status": "DOWNLOADED", "artist": art, "title": tit, "size": len(content)}
    except Exception as e:
        return {"track_id": tid, "status": "ERROR", "error": str(e), "artist": art, "title": tit}


def main():
    if not os.path.exists(DATA_JSON):
        print(f"Error: {DATA_JSON} not found!")
        return

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    # Filter target tracks: either currently dzcdn.net, or local audio missing
    target_tracks = [
        t for t in tracks
        if "dzcdn.net" in t.get("audio_preview_url", "") or t.get("audio_preview_url", "").startswith("/audio/")
    ]

    print(f"🎵 Total tracks to download/verify: {len(target_tracks)}")

    downloaded = 0
    already = 0
    failed = []

    # Parallel download with ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(download_track, t): t for t in target_tracks}
        for f in as_completed(futures):
            res = f.result()
            st = res["status"]
            if st == "DOWNLOADED":
                downloaded += 1
            elif st == "ALREADY_DOWNLOADED":
                already += 1
            else:
                failed.append((res["track_id"], res["artist"], res["title"], st))

            total_done = downloaded + already + len(failed)
            if total_done % 25 == 0 or total_done == len(target_tracks):
                print(f"Progress: [{total_done}/{len(target_tracks)}] (Downloaded: {downloaded}, Cached: {already}, Failed: {len(failed)})")

    print(f"\n✅ Finished downloading audio previews!")
    print(f"  - Newly downloaded: {downloaded}")
    print(f"  - Already downloaded: {already}")
    print(f"  - Failed: {len(failed)}")

    if failed:
        print("Sample failed:", failed[:10])

    # Update audio_preview_url to /audio/{track_id}.mp3 for all successfully downloaded tracks
    updated_count = 0
    for t in tracks:
        tid = t.get("track_id")
        mp3_path = os.path.join(AUDIO_DIR, f"{tid}.mp3")
        if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 50000:
            t["audio_preview_url"] = f"/audio/{tid}.mp3"
            updated_count += 1

    print(f"Updated {updated_count} tracks to local /audio/{{track_id}}.mp3 paths!")

    # Save to JSON
    with open(DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)
    print(f"Saved updated JSON to {DATA_JSON}")

    # Save to Excel
    df = pd.DataFrame(tracks)
    if "tags" in df.columns:
        df["tags"] = df["tags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df.to_excel(DATA_XLSX, index=False, engine="openpyxl")
    print(f"Saved updated Excel to {DATA_XLSX}")


if __name__ == "__main__":
    main()
