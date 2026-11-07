#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verified Song Lyrics Addition & Future-Proofing Tool
=====================================================
Allows developers and data engineers to add newly verified song lyrics
safely into the system with automated guardrails against hallucinations.

Usage:
  # Interactive mode:
  python tools/add_verified_song_lyrics.py

  # Command-line mode:
  python tools/add_verified_song_lyrics.py \
      --artist "Bodyslam" \
      --title "ความรัก" \
      --hook "เมื่อก่อนเคยรักมากเท่าไหร่ มันยังคงรักมากเท่านั้น / แต่ก็รู้ว่าไม่มีทาง ที่จะทำให้เธอกลับมารักฉัน / ได้แต่เก็บความทรงจำเอาไว้ในใจ" \
      --missing "กลับมารักฉัน" \
      --translation "However much I loved you before, I love you just as deeply now; though knowing you will never return."
"""

import argparse
import ast
import json
import os
import re
import subprocess
import sys
from typing import Dict, Any, Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

REGISTRY_PATH = os.path.join(REPO_ROOT, "generators", "music_data", "verified_lyrics_registry.py")
DATA_JSON_PATH = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")


def clean_text(text: str) -> str:
    return text.strip() if text else ""


def validate_input(artist: str, title: str, hook: str, missing: str) -> Optional[str]:
    """Strict guardrail checks before adding lyrics."""
    if not artist:
        return "Artist name cannot be empty."
    if not title:
        return "Song title cannot be empty."
    if not hook or len(hook.strip()) < 15:
        return f"Chorus hook is too short ({len(hook)} chars). Must be at least 15 characters (usually 3-5 lines separated by ' / ')."
    if not missing:
        return "missing_word cannot be empty."
    
    # Check that missing word is in the hook
    if missing not in hook and missing.lower() not in hook.lower():
        return f"missing_word '{missing}' is NOT found inside the provided lyrics_hook!"

    # Check that missing word doesn't reveal the song title
    clean_tit = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip().lower()
    clean_miss = missing.strip().lower()
    if clean_miss == clean_tit:
        return f"CRITICAL GUARDRAIL: missing_word '{missing}' cannot be identical to the song title '{title}'!"
    if len(clean_tit) >= 3 and clean_tit in clean_miss:
        return f"CRITICAL GUARDRAIL: missing_word '{missing}' contains the song title '{title}', which ruins the guessing game!"

    return None


def add_to_registry_file(artist: str, title: str, hook: str, missing: str, translation: str) -> bool:
    """Safely append entry to generators/music_data/verified_lyrics_registry.py."""
    if not os.path.exists(REGISTRY_PATH):
        print(f"❌ Error: {REGISTRY_PATH} not found.")
        return False

    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Find the closing bracket of VERIFIED_REGISTRY
    marker = "VERIFIED_REGISTRY: List[Dict[str, Any]] = ["
    if marker not in content:
        print("❌ Could not locate VERIFIED_REGISTRY definition in registry file.")
        return False

    # Check if entry already exists (by artist and title)
    escaped_art = re.escape(artist)
    escaped_tit = re.escape(title)
    pattern = rf'\{{\s*"artist":\s*"{escaped_art}",\s*"title":\s*"{escaped_tit}"'
    if re.search(pattern, content, re.IGNORECASE):
        print(f"ℹ️  Song '{artist} - {title}' already exists in registry. Updating existing entry...")
        # For simplicity and cleanliness, remove the existing block or append if fresh
        # Regex to match the dict block
        block_pattern = rf'\{{\s*"artist":\s*"{escaped_art}",\s*"title":\s*"{escaped_tit}".*?\}}'
        content = re.sub(block_pattern, "", content, flags=re.DOTALL)

    new_entry = f"""    {{
        "artist": "{artist}",
        "title": "{title}",
        "lyrics_hook": "{hook}",
        "missing_word": "{missing}",
        "translated_lyrics": "{translation}",
        "verified_by": "manual_entry",
        "source": "official_curated"
    }},\n"""

    # Insert right before the closing `]` of VERIFIED_REGISTRY
    split_target = "def normalize_text"
    if split_target in content:
        parts = content.split(split_target, 1)
        bracket_idx = parts[0].rfind("]")
        if bracket_idx != -1:
            prefix = parts[0][:bracket_idx].rstrip()
            if prefix.endswith("}"):
                prefix += ","
            updated_content = prefix + "\n" + new_entry + parts[0][bracket_idx:] + split_target + parts[1]
        else:
            print("❌ Could not locate closing bracket of VERIFIED_REGISTRY.")
            return False
    else:
        print(f"❌ Could not locate '{split_target}' marker.")
        return False

    # Guardrail: Verify Python syntax before writing to disk
    try:
        ast.parse(updated_content)
    except SyntaxError as e:
        print(f"❌ Syntax validation failed on updated registry content: {e}")
        return False

    with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
        f.write(updated_content)

    print(f"✅ Successfully written '{artist} - {title}' to {REGISTRY_PATH}")
    return True


def run_pipeline() -> bool:
    """Re-run master generator and automated validator."""
    print("\n🔄 Running Master Data Generator (syncing JSON & Excel)...")
    res_gen = subprocess.run([sys.executable, os.path.join(REPO_ROOT, "generators", "generate_music_master.py")])
    if res_gen.returncode != 0:
        print("❌ Generator run failed.")
        return False

    print("\n🔍 Running Automated Data Validator...")
    res_val = subprocess.run([sys.executable, os.path.join(REPO_ROOT, "tools", "validate_music_lyrics.py")])
    if res_val.returncode != 0:
        print("❌ Validation failed! Reverting might be required.")
        return False

    return True


def main():
    parser = argparse.ArgumentParser(description="Add verified song lyrics with automated anti-hallucination guardrails.")
    parser.add_argument("--artist", help="Artist name (e.g. Bodyslam)")
    parser.add_argument("--title", help="Song title (e.g. ความรัก)")
    parser.add_argument("--hook", help="Verified chorus lyrics (3-5 lines, separated by ' / ')")
    parser.add_argument("--missing", help="Evocative keyword from the hook to blank out")
    parser.add_argument("--translation", help="English translation of the chorus", default="")

    args = parser.parse_args()

    # If flags are provided, run CLI mode
    if args.artist and args.title and args.hook and args.missing:
        artist = clean_text(args.artist)
        title = clean_text(args.title)
        hook = clean_text(args.hook)
        missing = clean_text(args.missing)
        translation = clean_text(args.translation)
    else:
        print("="*65)
        print("  🎵 VERIFIED SONG LYRICS ADDITION TOOL (Anti-Hallucination Guard) 🎵")
        print("="*65)
        print("Please enter the song information below.\n")
        artist = clean_text(input("1. Artist name (e.g. Bodyslam): "))
        title = clean_text(input("2. Song title (e.g. ความรัก): "))
        hook = clean_text(input("3. Exact chorus lyrics (hook) [separate lines with ' / ']:\n   > "))
        missing = clean_text(input("4. Missing keyword from hook (MUST be inside hook, NOT title):\n   > "))
        translation = clean_text(input("5. English translation (optional):\n   > "))

    if not translation:
        translation = f"Iconic Chorus: {hook.split(' / ')[0]}..."

    # Validate against strict rules
    err = validate_input(artist, title, hook, missing)
    if err:
        print(f"\n❌ ERROR: {err}")
        sys.exit(1)

    print("\n📝 PREVIEW OF VERIFIED RECORD:")
    print(f"  • Artist:      {artist}")
    print(f"  • Title:       {title}")
    print(f"  • Chorus Hook: {hook}")
    print(f"  • Missing Word:{missing}")
    blank_preview = hook.replace(missing, "[___]", 1) if missing in hook else hook
    print(f"  • Blank Game:  {blank_preview}")
    print(f"  • Translation: {translation}")

    # Write to registry
    if not add_to_registry_file(artist, title, hook, missing, translation):
        sys.exit(1)

    # Sync and validate
    if not run_pipeline():
        sys.exit(1)

    print("\n🎉 ALL DONE! The song was added, synced to JSON & Excel, and passed 100% validation!")


if __name__ == "__main__":
    main()
