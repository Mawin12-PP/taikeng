import json
import os
import re
import time
import urllib.parse
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")

HEADERS = {"User-Agent": "TriviaLyricsBot/1.0 (Mozilla/5.0; admin@trivia-backend.com)"}

STOP_WORDS = {
    "the", "and", "that", "this", "with", "from", "you", "your", "they", "them", "what", "when", "where", "have", "been", "were", "will", "just", "like", "about",
    "ที่", "และ", "ใน", "ให้", "ก็", "มัน", "คือ", "มี", "จะ", "ได้", "ไป", "มา", "ไม่", "แต่", "ว่า", "เป็น", "เรา", "เธอ", "ฉัน", "เขา", "กัน", "เอง", "เอา", "อยู่", "ตรง", "ของ"
}

def clean_track_title(title: str) -> str:
    return re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()

def fetch_lrclib(artist: str, title: str):
    clean_title = clean_track_title(title)
    queries = [
        {"artist_name": artist, "track_name": clean_title},
        {"artist_name": artist, "track_name": title},
        {"track_name": clean_title}
    ]
    for q in queries:
        url = "https://lrclib.net/api/get?" + urllib.parse.urlencode(q)
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=4) as r:
                data = json.loads(r.read().decode("utf-8"))
                lyrics = data.get("plainLyrics")
                if lyrics:
                    return lyrics
        except Exception:
            pass
        time.sleep(0.05)
    return None

def extract_valid_hook_and_missing(artist: str, title: str, lyrics: str):
    if not lyrics:
        return None

    clean_tit = clean_track_title(title).lower()
    raw_lines = [l.strip() for l in lyrics.split("\n") if l.strip()]
    lines = [l for l in raw_lines if not (l.startswith("[") and l.endswith("]")) and not l.startswith("Lyrics") and not l.startswith("Verse")]

    if len(lines) < 3:
        return None

    # Try different slice windows around middle of the song
    best_candidate = None
    windows = [
        len(lines) // 2,
        len(lines) // 3,
        (len(lines) * 2) // 3
    ]

    for mid in windows:
        for span in [3, 2, 4]:
            start = max(0, mid - span // 2)
            chunk = lines[start:start + span]
            hook = " / ".join(chunk)
            if len(hook) < 25 or len(hook) > 220:
                continue

            # Pick missing word
            words = re.findall(r"[\w\u0E00-\u0E7F]+", hook)
            valid_words = []
            for w in words:
                wl = w.lower()
                if len(w) >= 3 and wl not in STOP_WORDS:
                    if wl != clean_tit and wl not in clean_tit and clean_tit not in wl:
                        # Verify blanking
                        blank = hook.replace(w, "[___]")
                        if "[___]" in blank and wl not in blank.lower():
                            valid_words.append(w)
            
            if valid_words:
                # Pick word with ideal length
                valid_words.sort(key=lambda x: (abs(len(x) - 6), -len(x)))
                chosen_word = valid_words[0]
                return {
                    "artist": artist,
                    "title": title,
                    "lyrics_hook": hook,
                    "missing_word": chosen_word,
                    "blank_sentence": hook.replace(chosen_word, "[___]"),
                    "translated_lyrics": f"Chorus lyrics from '{title}' by {artist}.",
                    "verified_by": "lrclib_api",
                    "source": "official_curated"
                }

    return None

with open(DATA_JSON, "r", encoding="utf-8") as f:
    tracks = json.load(f)

missing_tracks = [t for t in tracks if t.get("lyrics_status") == "missing"]
print(f"Total missing tracks: {len(missing_tracks)}")

success = []
for t in missing_tracks[:25]:
    artist = t["artist"]
    title = t["title"]
    lyrics = fetch_lrclib(artist, title)
    entry = extract_valid_hook_and_missing(artist, title, lyrics)
    if entry:
        print(f"✅ {artist} - {title}: missing='{entry['missing_word']}'")
        success.append(entry)
    else:
        print(f"❌ {artist} - {title}")

print(f"\nTested 25 tracks: {len(success)} successfully extracted!")
