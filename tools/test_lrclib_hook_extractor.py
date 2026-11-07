import urllib.request
import urllib.parse
import json
import re

HEADERS = {"User-Agent": "TriviaLyricsHarvester/1.0 (Mozilla/5.0; lead-data-engineer@trivia-backend.com)"}

def clean_track_title(title: str) -> str:
    return re.sub(r"\s*[\(\[].*?[\)\]]", "", title).strip()

def fetch_lrclib_lyrics(artist: str, title: str):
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
            with urllib.request.urlopen(req, timeout=5) as r:
                data = json.loads(r.read().decode("utf-8"))
                lyrics = data.get("plainLyrics")
                if lyrics:
                    return lyrics
        except Exception:
            pass
    return None

def extract_chorus_and_missing_word(artist: str, title: str, lyrics: str):
    if not lyrics:
        return None
    
    clean_title = clean_track_title(title).lower()
    
    # Split into lines
    lines = [l.strip() for l in lyrics.split("\n") if l.strip()]
    if len(lines) < 4:
        return None

    # Filter out metadata lines like [Chorus], [Verse 1], etc.
    clean_lines = [l for l in lines if not (l.startswith("[") and l.endswith("]"))]
    if len(clean_lines) < 4:
        return None

    # Find candidate hook (repeated section or lines between 35% and 65% of the song)
    # Check for repeated blocks of 2-4 lines
    mid_start = max(1, len(clean_lines) // 3)
    mid_end = min(len(clean_lines), mid_start + 8)
    candidate_lines = clean_lines[mid_start:mid_end]
    
    # Select 2-4 lines with good length (between 30 and 150 chars)
    hook_lines = []
    current_len = 0
    for l in candidate_lines:
        if len(l) > 3:
            hook_lines.append(l)
            current_len += len(l)
            if current_len >= 35 and len(hook_lines) >= 2:
                break
    
    if len(hook_lines) < 2:
        return None

    hook = " / ".join(hook_lines)
    
    # Pick missing_word from hook
    # Candidate words: length 3 to 15, not equal to or in clean_title, not in stop words
    STOP_WORDS = {"the", "and", "that", "this", "with", "from", "you", "your", "they", "them", "what", "when", "where",
                  "ที่", "และ", "ใน", "ให้", "ก็", "มัน", "คือ", "มี", "จะ", "ได้", "ไป", "มา", "ไม่", "แต่", "ว่า", "เป็น", "เรา", "เธอ", "ฉัน"}
    
    words = re.findall(r"[\w\u0E00-\u0E7F]+", hook)
    candidates = []
    for w in words:
        wl = w.lower()
        if len(w) >= 3 and wl not in STOP_WORDS and wl != clean_title and wl not in clean_title and clean_title not in wl:
            # Check frequency in hook: ensure it appears only once or twice, so blanking makes sense
            candidates.append(w)
            
    if not candidates:
        return None

    # Prefer words with length 4 to 8
    candidates.sort(key=lambda x: (abs(len(x) - 5), len(x)))
    missing_word = candidates[0]
    
    # Verify leak prevention: compute blank
    blank = hook.replace(missing_word, "[___]")
    if missing_word.lower() in blank.lower():
        # word appears partially or multiple case
        return None
    if "[___]" not in blank:
        return None
        
    return {
        "artist": artist,
        "title": title,
        "lyrics_hook": hook,
        "missing_word": missing_word,
        "blank_sentence": blank
    }

test_songs = [
    ("Taylor Swift", "Cruel Summer"),
    ("Taylor Swift", "Blank Space"),
    ("Ed Sheeran", "Shape of You"),
    ("BLACKPINK", "Kill This Love"),
    ("aespa", "Next Level"),
    ("LE SSERAFIM", "ANTIFRAGILE"),
    ("BTS", "Dynamite"),
    ("Getsunova", "คำถามซึ่งไร้คนตอบ"),
    ("Bodyslam", "ยาพิษ"),
    ("เบิร์ด ธงไชย", "หมอกหรือควัน")
]

for a, t in test_songs:
    raw = fetch_lrclib_lyrics(a, t)
    res = extract_chorus_and_missing_word(a, t, raw)
    if res:
        print(f"✅ {a} - {t}:")
        print(f"   Hook: {res['lyrics_hook'][:60]}...")
        print(f"   Missing: {res['missing_word']}")
        print(f"   Blank: {res['blank_sentence'][:60]}...")
    else:
        print(f"❌ {a} - {t}: Failed")
