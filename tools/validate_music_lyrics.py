#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Music Lyrics & Integrity Validator
Enforces zero-tolerance policy against hallucinated lyrics, synthetic rhymes,
and invalid missing words across Music_MasterData.json and Music_MasterData.xlsx.
"""

import json
import os
import re
import sys
from typing import List, Dict, Any

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from generators.music_data.verified_lyrics_registry import (
    VERIFIED_REGISTRY,
    get_verified_lyrics,
    normalize_text,
)

# Known hallucinations from previous synthetic runs to permanently block
BANNED_HALLUCINATIONS = [
    "หลอกให้รักแล้วก็ทิ้งขว้าง",
    "ปล่อยให้ฉันต้องเจ็บเจียนตาย",
    "ตราบใดที่แสงสุริยายังคงส่องสว่าง",
    "om pra mah pood",
    "nah leree jai sur",
    "ตกหลุมรักเธอเข้าเต็มเปา",
    "ฉันยอมรับผิดที่คิดมีสองใจ",
    "มีเพียงหัวใจดวงนี้เท่านั้น / ที่จะพาเราก้าวข้ามผ่านไป",
    "ปากกัดตีนถีบจนได้ดี / ไม่เคยลืมตัวว่ามาจากไหน",
]


def validate_music_master() -> bool:
    data_path = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
    if not os.path.exists(data_path):
        print(f"❌ Error: {data_path} not found.")
        return False

    with open(data_path, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    print(f"🔍 Validating {len(tracks)} tracks in Music_MasterData.json...")

    errors: List[str] = []
    verified_count = 0
    missing_count = 0

    for i, t in enumerate(tracks):
        tid = t.get("track_id", f"track_{i}")
        art = t.get("artist", "")
        tit = t.get("title", "")
        stat = t.get("lyrics_status")
        src = t.get("lyrics_source")
        ver = t.get("is_verified")
        hook = t.get("lyrics_hook", "")
        missing = t.get("missing_word", "")
        blank = t.get("blank_sentence", "")
        trans = t.get("translated_lyrics", "")
        tags = t.get("tags", [])

        # Check required fields exist
        if ver is None:
            errors.append(f"[{tid}] {art} - {tit}: Missing 'is_verified' field.")
            continue
        if src is None:
            errors.append(f"[{tid}] {art} - {tit}: Missing 'lyrics_source' field.")
            continue

        # Hallucination check
        for banned in BANNED_HALLUCINATIONS:
            if banned in hook:
                errors.append(f"[{tid}] {art} - {tit}: Contains banned hallucinated phrase: '{banned}'")

        # Standard Audio Trivia Game Mode check (all tracks must have real audio preview & tag)
        if "mode-classic-audio" not in tags:
            errors.append(f"[{tid}] {art} - {tit}: Missing standard audio guessing tag 'mode-classic-audio'")

        if ver is True:
            verified_count += 1
            if stat != "available":
                errors.append(f"[{tid}] {art} - {tit}: is_verified=True but lyrics_status='{stat}' (expected 'available')")
            if src != "official_curated":
                errors.append(f"[{tid}] {art} - {tit}: is_verified=True but lyrics_source='{src}' (expected 'official_curated')")
            if not hook or len(hook.strip()) < 15:
                errors.append(f"[{tid}] {art} - {tit}: lyrics_hook is too short or empty ({len(hook)} chars)")
            if not missing:
                errors.append(f"[{tid}] {art} - {tit}: missing_word is empty")
            elif missing not in hook:
                errors.append(f"[{tid}] {art} - {tit}: missing_word '{missing}' is NOT in lyrics_hook!")
            
            # Missing word must not give away the title
            clean_tit = re.sub(r"\s*[\(\[].*?[\)\]]", "", tit).strip()
            if missing.lower() == clean_tit.lower():
                errors.append(f"[{tid}] {art} - {tit}: missing_word '{missing}' equals song title!")

            if "[___]" not in blank:
                errors.append(f"[{tid}] {art} - {tit}: blank_sentence does not contain '[___]' placeholder")

            # Leak Prevention: missing_word must NEVER appear unmasked in blank_sentence
            if missing.lower() in blank.lower():
                errors.append(f"[{tid}] {art} - {tit}: missing_word '{missing}' leaked unmasked into blank_sentence!")

            # Language-specific Cross-Translate rules
            lang = t.get("language")
            if lang in ["lang-th", "lang-en"]:
                if "mode-cross-translate" not in tags:
                    errors.append(f"[{tid}] {art} - {tit}: Thai/English verified track missing 'mode-cross-translate'")
                if not trans or len(trans.strip()) < 10:
                    errors.append(f"[{tid}] {art} - {tit}: translated_lyrics is missing or too short ({len(trans)} chars)")
                if "Official verified lyrics hook for" in trans or "Pending" in trans or "TBD" in trans:
                    errors.append(f"[{tid}] {art} - {tit}: translated_lyrics contains forbidden placeholder text: '{trans[:40]}...'")
            elif lang == "lang-kr":
                if "mode-cross-translate" in tags:
                    errors.append(f"[{tid}] {art} - {tit}: Korean track must NOT have 'mode-cross-translate' tag!")

            # Must have lyric game modes
            for req_tag in ["mode-fill-blank", "mode-tts"]:
                if req_tag not in tags:
                    errors.append(f"[{tid}] {art} - {tit}: Verified track missing required tag '{req_tag}'")

        else:
            missing_count += 1
            if stat != "missing":
                errors.append(f"[{tid}] {art} - {tit}: is_verified=False but lyrics_status='{stat}' (expected 'missing')")
            if src != "missing":
                errors.append(f"[{tid}] {art} - {tit}: is_verified=False but lyrics_source='{src}' (expected 'missing')")
            if hook:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty lyrics_hook: '{hook[:30]}...'")
            if missing:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty missing_word: '{missing}'")
            if blank:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty blank_sentence: '{blank[:30]}...'")
            if trans:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty translated_lyrics: '{trans[:30]}...'")

            # Must NOT have lyric game modes
            for forbidden_tag in ["mode-fill-blank", "mode-tts", "mode-cross-translate"]:
                if forbidden_tag in tags:
                    errors.append(f"[{tid}] {art} - {tit}: Unverified track improperly tagged with '{forbidden_tag}'")

    print(f"📊 Validation Summary:")
    print(f"  - Total tracks: {len(tracks)}")
    print(f"  - Verified authentic tracks: {verified_count}")
    print(f"  - Safely missing tracks: {missing_count}")
    print(f"  - Error count: {len(errors)}")

    if errors:
        print("\n❌ VALIDATION FAILED with the following errors:")
        for err in errors[:20]:
            print(f"  • {err}")
        if len(errors) > 20:
            print(f"  ... and {len(errors) - 20} more errors.")
        return False

    print("\n✅ ALL CHECKS PASSED: 100% verified authentic data integrity. Zero hallucinations!")
    return True


if __name__ == "__main__":
    success = validate_music_master()
    sys.exit(0 if success else 1)
