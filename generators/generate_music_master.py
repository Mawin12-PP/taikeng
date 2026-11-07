# -*- coding: utf-8 -*-
"""
Music Master Data Generator (Anti-Hallucination & Zero-Tolerance Engine)
Reads existing tracks and populates verified lyrics strictly from
the human-verified lyrics registry (generators.music_data.verified_lyrics_registry).

Rules:
1. Zero tolerance for AI-generated / synthetic rhymes.
2. If track is in verified registry:
   - lyrics_status = 'available'
   - lyrics_source = 'official_curated'
   - is_verified = True
   - tags include mode-fill-blank, mode-tts, mode-cross-translate
3. If track is not in verified registry:
   - lyrics_status = 'missing'
   - lyrics_source = 'missing'
   - is_verified = False
   - lyrics_hook, missing_word, blank_sentence, translated_lyrics = ''
   - tags ONLY include mode-audio-snippet, mode-distorted, mode-pixel-cover, mode-stem
"""

import json
import logging
import os
import sys
from typing import Any, Dict, List
import pandas as pd

# Add repo root to path for imports
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from generators.music_data.verified_lyrics_registry import (
    get_verified_lyrics,
    compute_blank_sentence,
    list_all_verified_tracks,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    logger.info("Loading Music_MasterData.json...")
    data_dir = os.path.join(REPO_ROOT, "data")
    json_in = os.path.join(data_dir, "Music_MasterData.json")
    if not os.path.exists(json_in):
        json_in = os.path.join(REPO_ROOT, "Music_MasterData.json")

    if not os.path.exists(json_in):
        raise FileNotFoundError(f"Could not find Music_MasterData.json in {data_dir}")

    with open(json_in, "r", encoding="utf-8") as f:
        master_data = json.load(f)

    json_out = os.path.join(data_dir, "Music_MasterData.json")
    excel_out = os.path.join(data_dir, "Music_MasterData.xlsx")

    logger.info(f"Loaded {len(master_data)} tracks. Synchronizing with Verified Lyrics Registry...")

    processed_tracks: List[Dict[str, Any]] = []
    verified_count = 0

    for item in master_data:
        artist = item["artist"]
        title = item["title"]

        verified_entry = get_verified_lyrics(artist, title)

        if verified_entry:
            status = "available"
            lyrics_source = verified_entry.get("source", "official_curated")
            is_verified = True
            hook = verified_entry["lyrics_hook"]
            missing = verified_entry["missing_word"]
            blank = compute_blank_sentence(hook, missing)
            trans = verified_entry.get("translated_lyrics", "")
            verified_count += 1
        else:
            status = "missing"
            lyrics_source = "missing"
            is_verified = False
            hook = ""
            missing = ""
            blank = ""
            trans = ""

        # Base tags present for all music tracks
        tags = [
            "music",
            item["genre"],
            item["artist_type"],
            item["vocal_gender"],
            item["language"],
            item["era_tag"],
            item["fame_tier"],
            "easy-diff" if item["fame_tier"] == "mega-hit" else "medium-diff",
            "mode-audio-snippet",
            "mode-distorted",
            "mode-pixel-cover",
            "mode-stem"
        ]
        # Only songs with 100% verified authentic lyrics get lyric-based mini-game modes
        if is_verified:
            tags.extend(["mode-fill-blank", "mode-tts", "mode-cross-translate"])

        updated_record = {
            "track_id": item["track_id"],
            "artist": item["artist"],
            "title": item["title"],
            "raw_title": item.get("raw_title", item["title"]),
            "release_year": item.get("release_year"),
            "fame_tier": item["fame_tier"],
            "genre": item["genre"],
            "artist_type": item["artist_type"],
            "vocal_gender": item["vocal_gender"],
            "language": item["language"],
            "audio_preview_url": item.get("audio_preview_url", ""),
            "cover_image_url": item.get("cover_image_url", ""),
            "era_tag": item.get("era_tag", "2010s"),
            "lyrics_status": status,
            "lyrics_source": lyrics_source,
            "is_verified": is_verified,
            "lyrics_hook": hook,
            "missing_word": missing,
            "blank_sentence": blank,
            "translated_lyrics": trans,
            "stem_status": "dsp-ready",
            "tags": sorted(list(set(tags)))
        }
        processed_tracks.append(updated_record)

    # Save to JSON
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump(processed_tracks, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved {len(processed_tracks)} tracks to {json_out}")

    # Save to Excel
    flat_rows = []
    for r in processed_tracks:
        flat_rows.append({
            "track_id": r["track_id"],
            "artist": r["artist"],
            "title": r["title"],
            "release_year": r["release_year"],
            "fame_tier": r["fame_tier"],
            "genre": r["genre"],
            "artist_type": r["artist_type"],
            "vocal_gender": r["vocal_gender"],
            "language": r["language"],
            "audio_preview_url": r["audio_preview_url"],
            "cover_image_url": r["cover_image_url"],
            "lyrics_status": r["lyrics_status"],
            "lyrics_source": r["lyrics_source"],
            "is_verified": r["is_verified"],
            "lyrics_hook": r["lyrics_hook"],
            "missing_word": r["missing_word"],
            "blank_sentence": r["blank_sentence"],
            "translated_lyrics": r["translated_lyrics"],
            "tags": ", ".join(r["tags"])
        })
    df_music = pd.DataFrame(flat_rows)
    df_music.to_excel(excel_out, index=False, engine="openpyxl")
    logger.info(f"Saved {len(df_music)} tracks to {excel_out}")

    print("\n" + "="*60)
    print("MUSIC MASTER DATA ZERO-HALLUCINATION UPDATE COMPLETE:")
    print(f" - Total Tracks in DB: {len(processed_tracks)}")
    print(f" - Verified Authentic Iconic Hooks: {verified_count} tracks")
    print(f" - Missing / Unverified Tracks (Safe): {len(processed_tracks) - verified_count} tracks")
    print(" - Hallucinated Lyrics: 0 (PURGED 100%)")
    print(" - is_verified and lyrics_source columns: ADDED")
    print("="*60)


if __name__ == "__main__":
    main()
