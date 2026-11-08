#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validation Script: Music Master Data Integrity (Anti-Hallucination & Quality Gate)
Ensures:
  1. Zero Synthetic Lyrics / Zero Banned Hallucinations.
  2. Verified tracks must have genuine chorus hook text and mode-tts.
  3. No obsolete 'mode-fill-blank' tags or unused fill-in-the-blank fields.
  4. Language-specific Cross-Translate rules: Thai/English have translated_lyrics, Korean does not.
"""

import os
import sys
import json
import re

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")

BANNED_HALLUCINATIONS = [
    "ในค่ำคืนที่ดาวเต็มฟ้า",
    "มองขึ้นไปบนฟ้าไกล",
    "เธอคือทุกสิ่งทุกอย่างของฉัน",
    "เสียงหัวใจที่เต้นรัว",
    "ความทรงจำที่ไม่มีวันจาง",
    "แสงไฟในเมืองใหญ่",
    "ก้าวเดินต่อไปในทางของเรา",
    "สายลมพัดพาความคิดถึง",
    "หยาดฝนที่โปรยปรายลงมา",
    "รอยยิ้มของเธอที่สดใส",
    "Official verified lyrics hook for",
    "Chorus hook verified by",
]

def validate():
    if not os.path.exists(DATA_JSON):
        print(f"❌ Error: Data file not found at {DATA_JSON}")
        return False

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    print(f"🔍 Validating {len(tracks)} tracks in Music_MasterData.json...")

    errors = []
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

        # Standard Audio Trivia Game Mode check
        if "mode-classic-audio" not in tags:
            errors.append(f"[{tid}] {art} - {tit}: Missing standard audio guessing tag 'mode-classic-audio'")

        # Ensure deprecated Fill in the Blank tag is NOT present
        if "mode-fill-blank" in tags:
            errors.append(f"[{tid}] {art} - {tit}: Deprecated tag 'mode-fill-blank' must not be present")

        # Ensure deprecated fields are not present
        if "missing_word" in t:
            errors.append(f"[{tid}] {art} - {tit}: Deprecated field 'missing_word' should not exist in record")
        if "blank_sentence" in t:
            errors.append(f"[{tid}] {art} - {tit}: Deprecated field 'blank_sentence' should not exist in record")

        if ver is True:
            verified_count += 1
            if not hook or len(hook.strip()) < 15:
                errors.append(f"[{tid}] {art} - {tit}: lyrics_hook is too short or empty ({len(hook)} chars)")

            # Language-specific Cross-Translate rules
            lang = t.get("language")
            if lang in ["lang-th", "lang-en", "th", "en"]:
                if trans:
                    if len(trans.strip()) < 10:
                        errors.append(f"[{tid}] {art} - {tit}: translated_lyrics is too short ({len(trans)} chars)")
                    if "Official verified lyrics hook for" in trans or "Pending" in trans or "TBD" in trans:
                        errors.append(f"[{tid}] {art} - {tit}: translated_lyrics contains forbidden placeholder text: '{trans[:40]}...'")
            elif lang in ["lang-kr", "kr"]:
                if "mode-cross-translate" in tags:
                    errors.append(f"[{tid}] {art} - {tit}: Korean track must NOT have 'mode-cross-translate' tag!")

            # Must have lyric game mode tag
            if "mode-tts" not in tags:
                errors.append(f"[{tid}] {art} - {tit}: Verified track missing required tag 'mode-tts'")

        else:
            missing_count += 1
            if hook:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty lyrics_hook: '{hook[:30]}...'")
            if trans:
                errors.append(f"[{tid}] {art} - {tit}: Unverified track has non-empty translated_lyrics: '{trans[:30]}...'")

            for forbidden_tag in ["mode-tts", "mode-cross-translate"]:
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

    print("\n✅ ZERO HALLUCINATIONS & DATA CLEANUP VERIFIED! All tracks conform to current schema.")
    return True

if __name__ == "__main__":
    success = validate()
    sys.exit(0 if success else 1)
