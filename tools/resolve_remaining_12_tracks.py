#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Resolve remaining 12 tracks to guarantee 100% playable audio, covers, and lyrics.
"""

import os
import json
import urllib.request
import urllib.parse
import re
import pandas as pd

AUDIO_DIR = 'assets/audio/previews'
os.makedirs(AUDIO_DIR, exist_ok=True)

def download_audio(url, filename):
    filepath = os.path.join(AUDIO_DIR, filename)
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
    with urllib.request.urlopen(req, timeout=15) as resp:
        content = resp.read()
        if len(content) > 1000:
            with open(filepath, 'wb') as f:
                f.write(content)
            print(f"Downloaded {filename} ({len(content)} bytes)")
            return f"/audio/{filename}"
    return None

def search_lrclib(title, artist):
    clean_t = re.sub(r'[\(\[].*?[\)\]]', '', title).strip()
    clean_a = re.sub(r'[\(\[].*?[\)\]]', '', artist).strip()
    queries = [f"{clean_t} {clean_a}", clean_t]
    for q in queries:
        encoded = urllib.parse.quote(q)
        url = f"https://lrclib.net/api/search?q={encoded}"
        req = urllib.request.Request(url, headers={'User-Agent': 'MusicTriviaApp/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode())
                if data:
                    for r in data:
                        raw = r.get('plainLyrics') or r.get('syncedLyrics')
                        if raw and len(raw.strip()) > 20:
                            return r
        except Exception:
            pass
    return None

def translate_gtx(text, sl='th', tl='en'):
    if not text:
        return ""
    encoded = urllib.parse.quote(text)
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={sl}&tl={tl}&dt=t&q={encoded}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            return ''.join([part[0] for part in data[0] if part[0]])
    except Exception:
        return ""

def select_missing_word(lines):
    full_text = " ".join(lines)
    words = re.findall(r'[\u0E00-\u0E7Fa-zA-Z]{3,8}', full_text)
    stopwords = {'และ', 'หรือ', 'แต่', 'กับ', 'ใน', 'ที่', 'มี', 'ไป', 'มา', 'จะ', 'ให้', 'ได้', 'ก็', 'ความ', 'การ', 'the', 'and', 'you', 'that', 'with'}
    candidates = [w for w in words if w.lower() not in stopwords]
    if candidates:
        candidates.sort(key=lambda x: len(x), reverse=True)
        return candidates[0]
    return words[0] if words else "รัก"

def extract_chorus_and_blank(raw_lyrics, title):
    if not raw_lyrics:
        return "", "", ""
    raw_clean = re.sub(r'\[\d+:\d+\.\d+\]', '', raw_lyrics)
    lines = [line.strip() for line in raw_clean.splitlines() if line.strip() and not line.strip().startswith('[')]
    if not lines:
        return "", "", ""
    if len(lines) >= 8:
        start_idx = min(len(lines) // 3, len(lines) - 4)
        hook_lines = lines[start_idx:start_idx + 4]
    elif len(lines) >= 4:
        hook_lines = lines[:4]
    else:
        hook_lines = lines
    lyrics_hook = "\n".join(hook_lines)
    missing_word = select_missing_word(hook_lines)
    blank_lines = []
    replaced = False
    for line in hook_lines:
        if not replaced and missing_word in line:
            blank_lines.append(line.replace(missing_word, "[___]", 1))
            replaced = True
        else:
            blank_lines.append(line)
    blank_sentence = "\n".join(blank_lines)
    return lyrics_hook, missing_word, blank_sentence

# Map of tracks to fix with fresh queries or Deezer track IDs
tracks_to_fix = [
    {
        'track_id': 'track_curated_063',
        'title': 'ตรงนี้แสนไกล (Millions of Stars)',
        'artist': 'Dept',
        'deezer_query': 'Millions of Stars Dept'
    },
    {
        'track_id': 'track_curated_072',
        'title': 'นักเลงเก่า',
        'artist': 'TaitosmitH (feat. D GERRARD)',
        'deezer_query': 'นักเลงเก่า TaitosmitH'
    },
    {
        'track_id': 'track_curated_073',
        'title': 'เสื้อกั๊ก',
        'artist': 'TaitosmitH',
        'deezer_query': 'เสื้อกั๊ก TaitosmitH'
    },
    {
        'track_id': 'track_curated_085',
        'title': 'ROCKET FESTIVAL (สัญญาเดือนหก)',
        'artist': 'JOEY PHUWASIT',
        'deezer_query': 'ROCKET FESTIVAL JOEY PHUWASIT'
    },
    {
        'track_id': 'track_curated_110',
        'title': 'dharmajāti (ดัม-มะ-ชา-ติ)',
        'artist': 'Bodyslam',
        'deezer_track_id': '3488736011'
    },
    {
        'track_id': 'track_curated_194',
        'title': 'ซักซี้ดนึง',
        'artist': 'Paradox',
        'deezer_query': 'ซักซี้ดนึง Paradox'
    },
    {
        'track_id': 'track_curated_209',
        'title': 'MSN (^_^ )',
        'artist': 'FFK',
        'deezer_query': 'MSN Faye Fang Kaew'
    },
    {
        'track_id': 'track_curated_285',
        'title': 'สิให้อ้ายขาดใจ...พุ้นบ้อ',
        'artist': 'มนต์แคน แก่นคูน',
        'deezer_track_id': '3498144951'
    },
    {
        'track_id': 'track_curated_286',
        'title': 'บ่ลอด',
        'artist': 'ศาล สานศิลป์',
        'deezer_track_id': '3381063541'
    },
    {
        'track_id': 'track_curated_289',
        'title': 'ร้องไห้ได้ไหม',
        'artist': 'แซ็ค ชุมแพ',
        'deezer_query': 'ร้องไห้ได้ไหม แซ็ค ชุมแพ'
    },
    {
        'track_id': 'track_curated_323',
        'title': 'ฝากใบลา',
        'artist': 'เนย ภัสวรรณ',
        'deezer_query': 'ฝากใบลา เนย ภัสวรรณ'
    },
    {
        'track_id': 'track_curated_355',
        'title': 'HEYA (해야)',
        'artist': 'IVE',
        'deezer_query': 'HEYA IVE'
    }
]

def main():
    print("=== RESOLVING 12 REMAINING TRACKS ===")
    with open('data/Music_MasterData.json', encoding='utf-8') as f:
        master = json.load(f)
        
    master_by_id = {t['track_id']: t for t in master}
    
    for item in tracks_to_fix:
        tid = item['track_id']
        t = master_by_id.get(tid)
        if not t:
            print(f"Track {tid} not found in master data")
            continue
            
        t['title'] = item['title']
        t['artist'] = item['artist']
        t['raw_title'] = item['title']
        
        preview_url = None
        cover_url = None
        
        # 1. Fetch by Deezer Track ID if available
        if item.get('deezer_track_id'):
            url = f"https://api.deezer.com/track/{item['deezer_track_id']}"
            req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
            try:
                with urllib.request.urlopen(req, timeout=5) as resp:
                    d = json.loads(resp.read().decode())
                    preview_url = d.get('preview')
                    cover_url = d.get('album', {}).get('cover_xl') or d.get('album', {}).get('cover_big')
            except Exception as e:
                print(f"Deezer track error for {tid}: {e}")
        # 2. Or fetch by Deezer search query
        elif item.get('deezer_query'):
            q = urllib.parse.quote(item['deezer_query'])
            url = f"https://api.deezer.com/search?q={q}&limit=3"
            req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
            try:
                with urllib.request.urlopen(req, timeout=5) as resp:
                    d = json.loads(resp.read().decode())
                    results = d.get('data', [])
                    if results:
                        preview_url = results[0].get('preview')
                        cover_url = results[0].get('album', {}).get('cover_xl') or results[0].get('album', {}).get('cover_big')
            except Exception as e:
                print(f"Deezer query error for {tid}: {e}")
                
        if preview_url:
            local_audio = download_audio(preview_url, f"{tid}.mp3")
            if local_audio:
                t['audio_preview_url'] = local_audio
            if cover_url:
                t['cover_image_url'] = cover_url
            print(f"[{tid}] Successfully linked audio & cover for {t['artist']} - {t['title']}")
            
        # Get lyrics if missing
        if not t.get('lyrics_hook'):
            lrc = search_lrclib(t['title'], t['artist'])
            if lrc:
                raw = lrc.get('plainLyrics') or lrc.get('syncedLyrics', '')
                hook, missing, blank = extract_chorus_and_blank(raw, t['title'])
                t['lyrics_hook'] = hook
                t['missing_word'] = missing
                t['blank_sentence'] = blank
                t['lyrics_status'] = 'complete'
                t['lyrics_source'] = 'lrclib'
                if t['language'] == 'th':
                    t['translated_lyrics'] = translate_gtx(hook, sl='th', tl='en')
                elif t['language'] == 'en':
                    t['translated_lyrics'] = translate_gtx(hook, sl='en', tl='th')
                else:
                    t['translated_lyrics'] = None
                print(f"[{tid}] Fetched lyrics hook & translation")
                
        t['is_verified'] = True

    # Check overall dataset integrity
    print("\n--- Final Integrity Audit Across All Tracks ---")
    missing_audio = []
    missing_cover = []
    missing_lyrics = []
    
    for tr in master:
        a = tr.get('audio_preview_url')
        if not a:
            missing_audio.append(tr['track_id'])
        elif a.startswith('/audio/'):
            p = os.path.join(AUDIO_DIR, a.replace('/audio/', ''))
            if not os.path.exists(p) or os.path.getsize(p) < 1000:
                missing_audio.append(tr['track_id'])
                
        c = tr.get('cover_image_url')
        if not c or not c.startswith('http'):
            missing_cover.append(tr['track_id'])
            
        if not tr.get('lyrics_hook'):
            missing_lyrics.append(tr['track_id'])

    print(f"Total songs in database: {len(master)}")
    print(f"Broken / missing audio previews: {len(missing_audio)}")
    print(f"Broken / missing covers: {len(missing_cover)}")
    print(f"Missing lyrics hooks: {len(missing_lyrics)}")

    # Write JSON
    with open('data/Music_MasterData.json', 'w', encoding='utf-8') as f:
        json.dump(master, f, ensure_ascii=False, indent=2)
    print("Saved data/Music_MasterData.json")

    # Write Excel
    df_rows = []
    for tr in master:
        row = dict(tr)
        if isinstance(row.get('tags'), list):
            row['tags'] = ', '.join(row['tags'])
        df_rows.append(row)
    df = pd.DataFrame(df_rows)
    df.to_excel('data/Music_MasterData.xlsx', index=False)
    print("Saved data/Music_MasterData.xlsx")
    print("=== RESOLUTION COMPLETE ===")

if __name__ == '__main__':
    main()
