#!/usr/bin/env python3
"""
Supabase Database Ingestion Pipeline
Author: Lead Data Engineer

Uploads Geography_MasterData.json and Music_MasterData.json into Supabase PostgreSQL tables:
- public.geo_locations
- public.music_tracks

Usage:
  1. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env
  2. Run: python3 ingest_supabase.py
"""

import os
import json
import logging
from typing import List, Dict, Any
import requests
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_ANON_KEY", "")

def get_headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates"
    }

def batch_upsert(table_name: str, records: List[Dict[str, Any]], batch_size: int = 50):
    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in .env")
        return False

    endpoint = f"{SUPABASE_URL}/rest/v1/{table_name}"
    headers = get_headers()
    total = len(records)
    logger.info(f"Upserting {total} records into '{table_name}'...")

    for i in range(0, total, batch_size):
        chunk = records[i:i + batch_size]
        res = requests.post(endpoint, headers=headers, json=chunk)
        if res.status_code not in (200, 201):
            logger.error(f"Failed chunk {i//batch_size + 1}: {res.status_code} - {res.text}")
            return False
        logger.info(f"Progress: {min(i + batch_size, total)} / {total} records uploaded.")

    logger.info(f"Successfully uploaded all records to '{table_name}'!")
    return True

def prepare_geo_records(geo_json_path: str) -> List[Dict[str, Any]]:
    with open(geo_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []
    for r in data:
        t = r.get("type")
        if t in ["thai_landmark", "world_landmark"]:
            db_type = "landmark"
        elif t == "transit":
            db_type = "transit"
        elif t == "province":
            db_type = "province"
        elif t == "country":
            db_type = "country"
        else:
            db_type = "province"

        cleaned.append({
            "code": r.get("code"),
            "type": db_type,
            "name_th": r.get("name_th"),
            "name_en": r.get("name_en") or r.get("name_th"),
            "region": r.get("region"),
            "latitude": r.get("latitude"),
            "longitude": r.get("longitude"),
            "adjacent_to": r.get("adjacent_to", []),
            "media_urls": r.get("media_urls", {}),
            "hints": r.get("hints", {}),
            "tags": r.get("tags", [])
        })
    return cleaned

def prepare_music_records(music_json_path: str) -> List[Dict[str, Any]]:
    with open(music_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []
    for r in data:
        media_urls = {
            "audio_preview": r.get("audio_preview_url"),
            "cover_image": r.get("cover_image_url"),
            "stem_dsp_status": r.get("stem_status", "dsp-ready")
        }
        lyrics_payload = {
            "status": r.get("lyrics_status", "missing"),
            "source": r.get("lyrics_source", "missing"),
            "is_verified": r.get("is_verified", False)
        }
        if r.get("lyrics_hook"):
            lyrics_payload["hook_text"] = r["lyrics_hook"]
        if r.get("missing_word"):
            lyrics_payload["fill_in_the_blank"] = {
                "sentence": r.get("blank_sentence") or f"ท่อนฮุก: {r['lyrics_hook']}",
                "missing": r["missing_word"]
            }
        if r.get("translated_lyrics"):
            lyrics_payload["cross_translated"] = r["translated_lyrics"]

        cleaned.append({
            "spotify_id": r.get("track_id"),
            "artist": r.get("artist"),
            "title_th": r.get("title"),
            "title_en": r.get("raw_title") or r.get("title"),
            "release_year": r.get("release_year"),
            "popularity_score": 95 if r.get("fame_tier") == "mega-hit" else 75,
            "media_urls": media_urls,
            "lyrics": lyrics_payload,
            "lyrics_source": r.get("lyrics_source", "missing"),
            "is_verified": r.get("is_verified", False),
            "tags": r.get("tags", [])
        })
    return cleaned

def prepare_transit_records(transit_json_path: str) -> List[Dict[str, Any]]:
    with open(transit_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []
    for r in data:
        cleaned.append({
            "station_id": r.get("station_id"),
            "station_name_th": r.get("station_name_th"),
            "station_name_en": r.get("station_name_en"),
            "raw_name_th": r.get("raw_name_th"),
            "line_name": r.get("line_name"),
            "line_color": r.get("line_color"),
            "line_color_hex": r.get("line_color_hex"),
            "sequence_order": r.get("sequence_order"),
            "prev_station": r.get("prev_station"),
            "next_station": r.get("next_station"),
            "interchanges": r.get("interchanges", []),
            "latitude": r.get("latitude"),
            "longitude": r.get("longitude"),
            "nearby_landmarks": r.get("nearby_landmarks", []),
            "landmark_count": r.get("landmark_count", 0),
            "game_clues": r.get("game_clues", {}),
            "tags": r.get("tags", [])
        })
    return cleaned

def prepare_phonetic_records(phonetic_json_path: str) -> List[Dict[str, Any]]:
    with open(phonetic_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []
    for r in data:
        cleaned.append({
            "id": r.get("id"),
            "region": r.get("region"),
            "country": r.get("country"),
            "language": r.get("language"),
            "lang_code": r.get("lang_code"),
            "script": r.get("script"),
            "category": r.get("category"),
            "original_text": r.get("original_text"),
            "romanized_answer": r.get("romanized_answer"),
            "letter_count": r.get("letter_count"),
            "word_count": r.get("word_count"),
            "hangman_pattern": r.get("hangman_pattern"),
            "meaning_th": r.get("meaning_th"),
            "pronunciation_guide_th": r.get("pronunciation_guide_th"),
            "fun_fact_context": r.get("fun_fact_context"),
            "audio_url": r.get("audio_url")
        })
    return cleaned

def prepare_logo_records(json_path: str) -> List[Dict[str, Any]]:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cleaned = []
    for row in data:
        cleaned.append({
            "id": row.get("id"),
            "brand_name": row.get("brand_name"),
            "category": row.get("category"),
            "logo_url": row.get("logo_url"),
            "color_palette": row.get("color_palette"),
            "is_color_playable": row.get("is_color_playable", True),
            "zoom_config": row.get("zoom_config")
        })
    return cleaned

def prepare_picture_records(json_path: str) -> List[Dict[str, Any]]:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cleaned = []
    for row in data:
        cleaned.append({
            "image_id": row.get("image_id"),
            "category": row.get("category"),
            "answer_name": row.get("answer_name"),
            "accept_aliases": row.get("accept_aliases"),
            "image_url": row.get("image_url"),
            "hint": row.get("hint")
        })
    return cleaned

def prepare_english_records(json_path: str) -> List[Dict[str, Any]]:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cleaned = []
    for row in data:
        cleaned.append({
            "question_id": row.get("question_id"),
            "game_mode": row.get("game_mode"),
            "difficulty_level": row.get("difficulty_level"),
            "question_text": row.get("question_text"),
            "image_url": row.get("image_url"),
            "media_hint": row.get("media_hint"),
            "correct_answer": row.get("correct_answer"),
            "choices": row.get("choices"),
            "explanation_th": row.get("explanation_th")
        })
    return cleaned

def prepare_wordgame_records(json_path: str) -> List[Dict[str, Any]]:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cleaned = []
    for row in data:
        cleaned.append({
            "word": row.get("word"),
            "length": row.get("length"),
            "category": row.get("category"),
            "difficulty": row.get("difficulty"),
            "translation_th": row.get("translation_th"),
            "hint_en": row.get("hint_en"),
            "hint_th": row.get("hint_th")
        })
    return cleaned

def resolve_data_file(filename: str) -> str:
    candidates = [
        os.path.join("data", filename),
        os.path.join("..", "data", filename),
        filename,
        os.path.join(os.path.dirname(__file__), "..", "data", filename),
        os.path.join(os.path.dirname(__file__), filename)
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return filename

def main():
    if not os.path.exists(".env") and not os.path.exists(os.path.join(os.path.dirname(__file__), "..", ".env")):
        logger.warning(".env file not found. Create one with SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY to push to cloud.")
        return

    geo_file = resolve_data_file("Geography_MasterData.json")
    transit_file = resolve_data_file("Transit_MasterData.json")
    music_file = resolve_data_file("Music_MasterData.json")
    phonetic_file = resolve_data_file("Phonetic_Decoder_MasterData.json")
    logo_file = resolve_data_file("Logo_MasterData.json")
    picture_file = resolve_data_file("Picture_MasterData.json")
    english_file = resolve_data_file("English_MasterData.json")
    wordgame_file = resolve_data_file("WordGame_MasterData.json")

    if os.path.exists(geo_file):
        geo_rows = prepare_geo_records(geo_file)
        batch_upsert("geo_locations", geo_rows)

    if os.path.exists(transit_file):
        transit_rows = prepare_transit_records(transit_file)
        batch_upsert("transit_stations", transit_rows)

    if os.path.exists(music_file):
        music_rows = prepare_music_records(music_file)
        batch_upsert("music_tracks", music_rows)

    if os.path.exists(phonetic_file):
        phonetic_rows = prepare_phonetic_records(phonetic_file)
        batch_upsert("phonetic_vocabulary", phonetic_rows)

    if os.path.exists(logo_file):
        logo_rows = prepare_logo_records(logo_file)
        batch_upsert("logo_trivia", logo_rows)

    if os.path.exists(picture_file):
        picture_rows = prepare_picture_records(picture_file)
        batch_upsert("picture_reveal", picture_rows)

    if os.path.exists(english_file):
        english_rows = prepare_english_records(english_file)
        batch_upsert("english_proficiency", english_rows)

    if os.path.exists(wordgame_file):
        wordgame_rows = prepare_wordgame_records(wordgame_file)
        batch_upsert("wordgame_vocabulary", wordgame_rows)


if __name__ == "__main__":
    main()
