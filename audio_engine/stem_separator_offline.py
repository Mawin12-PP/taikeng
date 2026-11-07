#!/usr/bin/env python3
"""
Trivia Audio Stem Processor & Karaoke Offline Pipeline (Approach B)
Supports:
  1. Offline Stem Separation using Demucs (HTDemucs / htdemucs_ft)
  2. Fallback DSP Separation (Stereo Vocal Cancellation L-R + High/Low Pass)
  3. Batch processing of tracks from Music_MasterData.json
  4. Generation of data/stems_manifest.json with instrumental URLs
"""

import os
import sys
import json
import argparse
import subprocess
import shutil
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STEMS_DIR = DATA_DIR / "stems"
MANIFEST_PATH = DATA_DIR / "stems_manifest.json"
MUSIC_MASTER_PATH = DATA_DIR / "Music_MasterData.json"

def download_audio_preview(preview_url: str, dest_path: Path) -> bool:
    """Download 30s audio preview from CDN"""
    try:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(preview_url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        })
        with urllib.request.urlopen(req, timeout=15) as resp, open(dest_path, "wb") as f:
            f.write(resp.read())
        return True
    except Exception as e:
        print(f"  [ERROR] Failed to download {preview_url}: {e}")
        return False

def check_demucs_installed() -> bool:
    """Check if demucs is installed in current Python env or system PATH"""
    try:
        res = subprocess.run(["demucs", "--help"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return res.returncode == 0
    except FileNotFoundError:
        # Check python -m demucs
        try:
            res = subprocess.run([sys.executable, "-m", "demucs", "--help"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return res.returncode == 0
        except Exception:
            return False

def separate_with_demucs(input_file: Path, output_dir: Path) -> dict:
    """
    Run Demucs to separate track into vocals, drums, bass, other (instrumental = drums + bass + other)
    """
    cmd = [
        sys.executable, "-m", "demucs",
        "--two-stems=vocals", # Separates vocals vs instrumental (no_vocals)
        "-n", "htdemucs",
        "-o", str(output_dir),
        str(input_file)
    ]
    try:
        # Check if demucs cli exists
        if shutil.which("demucs"):
            cmd[0] = "demucs"
            cmd.pop(1)
            cmd.pop(1)
        
        print(f"  [Demucs] Running separation on {input_file.name}...")
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode != 0:
            print(f"  [Demucs Error] {result.stderr[:300]}")
            return {}
        
        # Locate generated stems
        stem_track_dir = output_dir / "htdemucs" / input_file.stem
        instrumental_path = stem_track_dir / "no_vocals.wav"
        vocals_path = stem_track_dir / "vocals.wav"
        
        stems = {}
        if instrumental_path.exists():
            stems["instrumental"] = str(instrumental_path)
        if vocals_path.exists():
            stems["vocals"] = str(vocals_path)
        return stems
    except Exception as e:
        print(f"  [Demucs Exception] {e}")
        return {}

def separate_with_dsp_fallback(input_file: Path, output_dir: Path) -> dict:
    """
    Native DSP Fallback (OOPS - Out Of Phase Stereo Vocal Cancellation)
    Uses macOS afconvert or native python audio processing if Demucs isn't available
    """
    stem_track_dir = output_dir / "dsp" / input_file.stem
    stem_track_dir.mkdir(parents=True, exist_ok=True)
    instrumental_path = stem_track_dir / "instrumental.wav"

    # Try scipy/soundfile or afconvert
    try:
        import numpy as np
        import soundfile as sf
        data, samplerate = sf.read(str(input_file))
        if len(data.shape) == 2 and data.shape[1] >= 2:
            # L - R cancels center-panned vocals
            center_cut = (data[:, 0] - data[:, 1]) / 2.0
            # Stereo representation with cancelled center
            out = np.column_stack((center_cut, center_cut))
            sf.write(str(instrumental_path), out, samplerate)
            return {"instrumental": str(instrumental_path)}
    except ImportError:
        pass

    # If python packages not available, report instruction
    print("  [DSP Note] For highest quality AI isolation, install Demucs: `pip install demucs`")
    return {}

def process_track(track: dict, method="auto") -> dict:
    track_id = track.get("track_id") or track.get("id") or str(hash(track.get("title", "")))
    preview_url = track.get("audio_preview_url")
    if not preview_url:
        return {}

    track_out_dir = STEMS_DIR / str(track_id)
    raw_preview = track_out_dir / "preview.m4a"
    
    if not raw_preview.exists():
        ok = download_audio_preview(preview_url, raw_preview)
        if not ok:
            return {}

    stems = {}
    use_demucs = (method in ["auto", "demucs"]) and check_demucs_installed()
    if use_demucs:
        stems = separate_with_demucs(raw_preview, track_out_dir)
    
    if not stems and method in ["auto", "dsp"]:
        stems = separate_with_dsp_fallback(raw_preview, track_out_dir)

    return {
        "track_id": track_id,
        "title": track.get("title"),
        "artist": track.get("artist"),
        "raw_preview": str(raw_preview),
        "stems": stems
    }

def main():
    parser = argparse.ArgumentParser(description="Trivia Audio Offline Stem Separator (Approach B)")
    parser.add_argument("--limit", type=int, default=5, help="Number of tracks to process")
    parser.add_argument("--track-id", type=str, default=None, help="Specific track_id to process")
    parser.add_argument("--method", choices=["auto", "demucs", "dsp"], default="auto", help="Separation method")
    parser.add_argument("--info", action="store_true", help="Show system status and Demucs availability")
    args = parser.parse_args()

    if args.info:
        demucs_ok = check_demucs_installed()
        print("=== Offline Stem Separator Status ===")
        print(f"Demucs installed: {'✅ Yes' if demucs_ok else '❌ No (Run: pip install demucs)'}")
        print(f"Stems output dir: {STEMS_DIR}")
        print(f"Manifest path:    {MANIFEST_PATH}")
        return

    if not MUSIC_MASTER_PATH.exists():
        print(f"[ERROR] {MUSIC_MASTER_PATH} not found.")
        return

    with open(MUSIC_MASTER_PATH, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    if args.track_id:
        targets = [t for t in tracks if (t.get("track_id") == args.track_id or t.get("id") == args.track_id)]
    else:
        targets = tracks[:args.limit]

    print(f"Processing {len(targets)} tracks for Karaoke/Stem separation (Method: {args.method})...")
    manifest = {}
    if MANIFEST_PATH.exists():
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception:
            manifest = {}

    for idx, t in enumerate(targets, 1):
        print(f"[{idx}/{len(targets)}] {t.get('artist')} - {t.get('title')}")
        res = process_track(t, method=args.method)
        if res and res.get("stems"):
            manifest[res["track_id"]] = res
            print(f"  ✅ Stems ready: {list(res['stems'].keys())}")

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"\n[DONE] Updated manifest with {len(manifest)} processed tracks -> {MANIFEST_PATH}")

if __name__ == "__main__":
    main()
