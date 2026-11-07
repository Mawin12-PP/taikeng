#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DEPRECATED SCRIPT NOTICE:
-------------------------
`fix_music_missing_word.py` has been deprecated and replaced by the
Zero-Hallucination Architecture:
1. Canonical Registry: `generators/music_data/verified_lyrics_registry.py`
2. Master Generator:   `generators/generate_music_master.py`
3. Validator:          `tools/validate_music_lyrics.py`
4. Add New Song Tool:  `tools/add_verified_song_lyrics.py`

DO NOT hardcode unverified rhyming lyrics here.
"""

import sys

def main():
    print("⚠️  NOTICE: This script is deprecated.")
    print("Please use:")
    print("  - 'tools/add_verified_song_lyrics.py' to add new songs safely.")
    print("  - 'generators/generate_music_master.py' to sync master data.")
    print("  - 'tools/validate_music_lyrics.py' to validate lyrics integrity.")
    sys.exit(0)

if __name__ == "__main__":
    main()
