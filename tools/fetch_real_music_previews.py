import json
import os
import re
import time
import urllib.parse
import urllib.request
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
DATA_XLSX = os.path.join(REPO_ROOT, "data", "Music_MasterData.xlsx")
CACHE_FILE = os.path.join(REPO_ROOT, "tools", "itunes_audio_cache.json")

HEADERS = {"User-Agent": "TriviaAudioFetcher/1.0 (Mozilla/5.0; lead-data-engineer@trivia-backend.com)"}

def clean_track_title(title: str) -> str:
    # Remove parenthetical extras like (Feat. ...), [Official MV]
    clean = re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()
    return clean

def query_itunes(artist: str, title: str):
    clean_title = clean_track_title(title)
    # 1. Try with country=th
    queries = [
        f"{artist} {clean_title}",
        f"{artist} {title}",
        clean_title
    ]
    for q in queries:
        for country in ["th", "us", "kr", "jp", ""]:
            country_param = f"&country={country}" if country else ""
            url = f"https://itunes.apple.com/search?term={urllib.parse.quote(q)}&media=music&entity=song{country_param}&limit=2"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=5) as r:
                    res = json.loads(r.read().decode("utf-8"))
                    for item in res.get("results", []):
                        prev = item.get("previewUrl")
                        art = item.get("artworkUrl100", "").replace("100x100bb", "600x600bb")
                        if prev:
                            return prev, art, "itunes"
            except Exception:
                pass
            time.sleep(0.1)
    return None, None, None

def query_deezer(artist: str, title: str):
    clean_title = clean_track_title(title)
    q = f"{artist} {clean_title}"
    url = f"https://api.deezer.com/search?q={urllib.parse.quote(q)}&limit=1"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=5) as r:
            res = json.loads(r.read().decode("utf-8"))
            for item in res.get("data", []):
                prev = item.get("preview")
                art = item.get("album", {}).get("cover_big") or item.get("album", {}).get("cover_medium")
                if prev:
                    return prev, art, "deezer"
    except Exception:
        pass
    return None, None, None

def main():
    if not os.path.exists(DATA_JSON):
        print(f"Error: {DATA_JSON} not found.")
        return

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        tracks = json.load(f)

    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}

    placeholders = [t for t in tracks if "track_expanded_" in (t.get("audio_preview_url") or "")]
    print(f"Total tracks to process: {len(placeholders)}")

    updated_count = 0
    for idx, t in enumerate(placeholders, 1):
        artist = t["artist"]
        title = t["title"]
        cache_key = f"{artist} - {title}"

        prev, art, src = None, None, None
        if cache_key in cache:
            prev = cache[cache_key].get("preview")
            art = cache[cache_key].get("artwork")
            src = cache[cache_key].get("source")
        else:
            prev, art, src = query_itunes(artist, title)
            if not prev:
                prev, art, src = query_deezer(artist, title)
            
            cache[cache_key] = {"preview": prev, "artwork": art, "source": src}
            time.sleep(0.2)

        if prev:
            t["audio_preview_url"] = prev
            if art:
                t["cover_image_url"] = art
            updated_count += 1
            print(f"[{idx}/{len(placeholders)}] ✅ {artist} - {title} ({src})")
        else:
            print(f"[{idx}/{len(placeholders)}] ❌ Not found: {artist} - {title}")

        if idx % 20 == 0:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=2)

    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

    # Save to JSON
    with open(DATA_JSON, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)
    print(f"Saved updated JSON to {DATA_JSON} (Successfully updated {updated_count}/{len(placeholders)})")

    # Update Excel
    df = pd.DataFrame(tracks)
    # Format tags for Excel
    if "tags" in df.columns:
        df["tags"] = df["tags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df.to_excel(DATA_XLSX, index=False, engine="openpyxl")
    print(f"Saved updated Excel to {DATA_XLSX}")

if __name__ == "__main__":
    main()
