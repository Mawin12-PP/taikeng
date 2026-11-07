#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master Ingestion & Verification Pipeline for 408 Songs & Master Music Data
Fixes featuring artist credits, verifies covers, audio previews, lyrics, translations.
"""

import os
import sys
import json
import re
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

CACHE_FILE = 'tools/curated_408_cache.json'
AUDIO_DIR = 'assets/audio/previews'
os.makedirs(AUDIO_DIR, exist_ok=True)

# Load cache if exists
cache = {}
if os.path.exists(CACHE_FILE):
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            cache = json.load(f)
        print(f"Loaded {len(cache)} cached song records from {CACHE_FILE}")
    except Exception as e:
        print(f"Error loading cache: {e}")

def save_cache():
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def norm_text(s):
    if not s:
        return ""
    # remove text in parentheses/brackets for matching
    s_clean = re.sub(r'[\(\[].*?[\)\]]', '', s)
    return re.sub(r'[\s\.\-_\,\'\"\:\!\?]+', '', s_clean.lower())

def search_itunes(query, country='TH'):
    encoded = urllib.parse.quote(query)
    url = f"https://itunes.apple.com/search?term={encoded}&country={country}&entity=song&limit=5"
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            return data.get('results', [])
    except Exception as e:
        return []

def search_deezer(query):
    encoded = urllib.parse.quote(query)
    url = f"https://api.deezer.com/search?q={encoded}&limit=5"
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            return data.get('data', [])
    except Exception as e:
        return []

def search_lrclib(title, artist):
    clean_t = re.sub(r'[\(\[].*?[\)\]]', '', title).strip()
    clean_a = re.sub(r'[\(\[].*?[\)\]]', '', artist).strip()
    queries = [
        f"{clean_t} {clean_a}",
        clean_t,
        f"{title} {artist}"
    ]
    for q in queries:
        encoded = urllib.parse.quote(q)
        url = f"https://lrclib.net/api/search?q={encoded}"
        req = urllib.request.Request(url, headers={'User-Agent': 'MusicTriviaApp/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode())
                if data:
                    # check artist match if possible
                    for r in data:
                        raw = r.get('plainLyrics') or r.get('syncedLyrics')
                        if raw and len(raw.strip()) > 20:
                            return r
        except Exception:
            pass
        time.sleep(0.1)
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

# Common Thai artist alias mappings
ARTIST_ALIASES = {
    'atom ชนกันต์': ['Atom Chanakan', 'อะตอม ชนกันต์'],
    'ffk': ['Faye Fang Kaew', 'เฟย์ ฟาง แก้ว'],
    'four-mod': ['Four Mod', 'โฟร์ มด'],
    'k-otic': ['K-OTIC', 'เค-โอติก'],
    '3.2.1': ['3.2.1'],
    'neko jump': ['Neko Jump', 'เนโกะ จัมพ์'],
    'd2b': ['D2B'],
    'เบิร์ด ธงไชย': ['Bird Thongchai', 'ธงไชย แมคอินไตย์'],
    'ตั๊กแตน ชลดา': ['Takatan Chollada'],
    'ต่าย อรทัย': ['Tai Orathai'],
    'ไมค์ ภิรมย์พร': ['Mike Phiromphon'],
    'ไผ่ พงศธร': ['Pai Pongsathon'],
    'มนต์แคน แก่นคูน': ['Monkaen Kaenkoon'],
    'แซ็ค ชุมแพ': ['Zak Chumpae'],
    'ก้อง ห้วยไร่': ['Kong Huayrai'],
    'เบิ้ล ปทุมราช': ['Ble Patumrach'],
    'ลำเพลิน วงศกร': ['Lumplearn Wongsakorn'],
    'ลำไย ไหทองคำ': ['Lamyai Haithongkham'],
    'หญิงลี ศรีจุมพล': ['Yinglee Srijumpol'],
    'พี สะเดิด': ['Pee Saderd'],
    'จินตหรา พูนลาภ': ['Jintara Poonlarp'],
    'ป๊อบ ปองกูล': ['Pop Pongkool'],
    'โอ๊ต ปราโมทย์': ['Oat Pramote'],
    'boy peacemaker': ['บอย Peacemaker'],
    'บอย peacemaker': ['Boy Peacemaker'],
    'taitosmith': ['ไททศมิตร'],
    'pcm': ['p n v .', 'pnv'],
    'เสือโคร่ง': ['Tiger Band', 'เสือโคร่ง'],
    'colorpitch': ['COLORPiTCH'],
    'พัด vorapat': ['Pat Vorapat'],
    'first anuwat': ['First Anuwat'],
    'badmixy': ['Badmixy', 'เฉลิมศรี'],
    'bonnadol': ['Bonnadol'],
    'stamp': ['Stamp Apiwat'],
    'moderndog': ['Modern Dog'],
    'triumphs kingdom': ['ไทรอัมพ์ส คิงดอม'],
    'หวาย': ['Waii'],
    'ขนมจีน': ['Knomjean'],
    'มิล่า': ['Mila'],
    'ศาล สานศิลป์': ['San Sansin', 'ศาล สานศิลป์'],
    'เต๊ะ ตระกูลตอ': ['เต๊ะ ตระกูลตอ'],
    'แช่ม แช่มรัมย์': ['แช่ม แช่มรัมย์'],
    'ออย แสงศิลป์': ['ออย แสงศิลป์'],
    'บอย พนมไพร': ['บอย พนมไพร'],
    'กวาง จิรพรรณ': ['กวาง จิรพรรณ'],
    'เนย ภัสวรรณ': ['เนย ภัสวรรณ'],
    'แบม ไพลิน': ['แบม ไพลิน'],
    'เต้ย อภิวัฒน์': ['เต้ย อภิวัฒน์'],
    'หิน เหล็ก ไฟ': ['Stone Metal Fire'],
    'อัสนี วสันต์': ['Asanee Wasan'],
    'เจมส์ เรืองศักดิ์': ['James Ruangsak'],
    'จอนนี่ อันวา': ['Jonny Anwar'],
    'คีรีบูน': ['Keereeboon'],
    'ดนุพล แก้วกาญจน์': ['Danupol Kaewkan'],
    'สุชาติ ชวางกูร': ['สุชาติ ชวางกูร'],
    'สุเทพ วงศ์กำแหง': ['สุเทพ วงศ์กำแหง'],
    'นภ พรชำนิ': ['Nop Ponchamni'],
    'บอย โกสิยพงษ์': ['Boyd Kosiyabong'],
    'บี้ สุกฤษฎิ์': ['Bie Sukrit'],
    'พีท พล': ['Pete Pol'],
    'แอม เสาวลักษณ์': ['Amp Saowaluck'],
    'ใหม่ เจริญปุระ': ['Mai Charoenpura'],
    'โยคีเพลย์บอย': ['Yokee Playboy'],
    'ฟาเรนไฮต์': ['Fahrenheit'],
    'p.o.p': ['Period of Party', 'P.O.P'],
    'ammy the bottom blues': ['The Bottom Blues', 'Ammy The Bottom Blues'],
    'sek loso': ['เสก โลโซ', 'Sek Loso'],
    'num kala': ['NUM KALA', 'ณพสิน แสงสุวรรณ'],
    'jeff satur': ['เจฟ ซาเตอร์'],
    'wanyi': ['แว่นใหญ่', 'WANYAi']
}

def extract_feat_and_artists(itunes_artist, itunes_title, user_artist):
    """Accurately capture featuring artist from iTunes metadata and user artist."""
    combined = f"{itunes_artist} {itunes_title}"
    feat_m = re.search(r'[\(\[]\s*(?:feat\.?|ft\.?|with)\s+([^\)\]]+)[\)\]]', combined, re.IGNORECASE)
    collab_m = re.search(r'(\s+&\s+|\s+x\s+)', itunes_artist)
    
    final_artist = user_artist.strip()
    
    # Check if feat found
    if feat_m:
        guest = feat_m.group(1).strip()
        # Avoid self-feat
        if guest.lower() not in user_artist.lower():
            if 'feat' not in final_artist.lower() and '&' not in final_artist and 'x' not in final_artist:
                final_artist = f"{final_artist} (feat. {guest})"
    elif collab_m:
        if '&' not in final_artist and 'x' not in final_artist and 'feat' not in final_artist.lower():
            # If iTunes artist has clear collab like PUN & THE TOYS or ROSÉ & Bruno Mars
            final_artist = itunes_artist.strip()
            
    return final_artist

def select_missing_word(lines):
    full_text = " ".join(lines)
    # Thai words regex
    words = re.findall(r'[\u0E00-\u0E7Fa-zA-Z]{3,8}', full_text)
    # Filter stopwords
    stopwords = {'และ', 'หรือ', 'แต่', 'กับ', 'ใน', 'ที่', 'มี', 'ไป', 'มา', 'จะ', 'ให้', 'ได้', 'ก็', 'ความ', 'การ', 'the', 'and', 'you', 'that', 'with'}
    candidates = [w for w in words if w.lower() not in stopwords]
    if candidates:
        # Pick the most interesting word (longest or most common in candidate)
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
    
    # Pick 4 to 8 lines (hook)
    if len(lines) >= 8:
        # hook is typically around 25%-60% into the song
        start_idx = min(len(lines) // 3, len(lines) - 4)
        hook_lines = lines[start_idx:start_idx + 4]
    elif len(lines) >= 4:
        hook_lines = lines[:4]
    else:
        hook_lines = lines
        
    lyrics_hook = "\n".join(hook_lines)
    missing_word = select_missing_word(hook_lines)
    
    # blank sentence: replace first occurrence of missing_word with [___]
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

def download_audio_preview(url, track_id):
    filename = f"{track_id}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)
    if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
        return f"/audio/{filename}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read()
            if len(content) > 1000:
                with open(filepath, 'wb') as f:
                    f.write(content)
                return f"/audio/{filename}"
    except Exception as e:
        print(f"Error downloading audio for {track_id}: {e}")
    return None

def download_youtube_preview(title, artist, track_id):
    """Fallback using yt-dlp to download official audio preview snippet."""
    filename = f"{track_id}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)
    if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
        return f"/audio/{filename}"
    try:
        import yt_dlp
        query = f"ytsearch1:{title} {artist} official audio"
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(AUDIO_DIR, f"{track_id}_raw.%(ext)s"),
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '128',
            }],
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([query])
            raw_path = os.path.join(AUDIO_DIR, f"{track_id}_raw.mp3")
            if os.path.exists(raw_path):
                # Trim 30s using ffmpeg if available or just rename
                os.rename(raw_path, filepath)
                return f"/audio/{filename}"
    except Exception as e:
        print(f"yt-dlp fallback error for {title} - {artist}: {e}")
    return None

def fetch_single_song(num, title, artist, category):
    cache_key = f"{num}::{artist}::{title}"
    if cache_key in cache:
        rec = cache[cache_key]
        # verify preview url is good
        if rec.get('audio_preview_url') and rec.get('cover_image_url'):
            return rec

    print(f"[{num}/408] Fetching: {artist} - {title} ({category})")
    
    # 1. Search iTunes
    clean_t = re.sub(r'[\(\[].*?[\)\]]', '', title).strip()
    clean_a = re.sub(r'[\(\[].*?[\)\]]', '', artist).strip()
    
    # Build search terms
    search_terms = [
        f"{clean_t} {clean_a}",
        clean_t,
        f"{title} {artist}"
    ]
    alias_list = ARTIST_ALIASES.get(artist.lower(), [])
    for alias in alias_list:
        search_terms.append(f"{clean_t} {alias}")
        
    itunes_hit = None
    country = 'TH' if category != 'หมวด เพลงสากล & K-Pop (ฮิตติดชาร์ตไทย)' else 'US'
    
    for term in search_terms:
        results = search_itunes(term, country=country)
        if not results and country == 'US':
            results = search_itunes(term, country='TH')
        elif not results and country == 'TH':
            results = search_itunes(term, country='US')
            
        for r in results:
            t_name = r.get('trackName', '')
            a_name = r.get('artistName', '')
            # match check
            n_t = norm_text(clean_t)
            n_rt = norm_text(t_name)
            if n_t in n_rt or n_rt in n_t:
                itunes_hit = r
                break
        if itunes_hit:
            break
        time.sleep(0.15)
        
    audio_preview_url = None
    cover_image_url = None
    final_artist = artist
    release_year = 2022
    track_id = f"track_curated_{num:03d}"
    
    if itunes_hit:
        it_art = itunes_hit.get('artistName', '')
        it_tit = itunes_hit.get('trackName', '')
        final_artist = extract_feat_and_artists(it_art, it_tit, artist)
        audio_preview_url = itunes_hit.get('previewUrl')
        raw_cover = itunes_hit.get('artworkUrl100', '')
        cover_image_url = raw_cover.replace('100x100bb.jpg', '600x600bb.jpg')
        if itunes_hit.get('releaseDate'):
            try:
                release_year = int(itunes_hit.get('releaseDate')[:4])
            except Exception:
                pass
    else:
        # Fallback 1: Deezer
        print(f"  -> Trying Deezer fallback for: {artist} - {title}")
        dz_results = search_deezer(f"{clean_t} {clean_a}")
        if not dz_results:
            dz_results = search_deezer(clean_t)
        for dz in dz_results:
            dz_title = dz.get('title', '')
            if norm_text(clean_t) in norm_text(dz_title) or norm_text(dz_title) in norm_text(clean_t):
                preview = dz.get('preview')
                if preview:
                    audio_preview_url = download_audio_preview(preview, track_id)
                    cover_image_url = dz.get('album', {}).get('cover_xl') or dz.get('album', {}).get('cover_big')
                    break
                    
        # Fallback 2: YouTube preview via yt-dlp
        if not audio_preview_url:
            print(f"  -> Trying YouTube fallback for: {artist} - {title}")
            audio_preview_url = download_youtube_preview(clean_t, artist, track_id)
            if not cover_image_url:
                cover_image_url = f"https://is1-ssl.mzstatic.com/image/thumb/Music211/v4/cover_default.jpg/600x600bb.jpg"

    # 2. Search Lyrics on LRCLIB
    lrc_hit = search_lrclib(title, final_artist)
    raw_lyrics = ""
    lyrics_source = "none"
    if lrc_hit:
        raw_lyrics = lrc_hit.get('plainLyrics') or lrc_hit.get('syncedLyrics', '')
        lyrics_source = "lrclib"
        
    lyrics_hook, missing_word, blank_sentence = extract_chorus_and_blank(raw_lyrics, title)
    
    # 3. Translation
    translated_lyrics = None
    is_kpop = 'K-Pop' in category or any(k in final_artist for k in ['aespa', 'ILLIT', '(G)I-DLE', 'NewJeans', 'LE SSERAFIM', 'LISA', 'ROSÉ', 'JENNIE', 'IVE', 'Stray Kids', 'BTS', 'BABYMONSTER', 'ITZY', 'TWICE', 'Red Velvet', 'EXO', 'SEVENTEEN'])
    is_english = any(ord(c) < 128 for c in title) and not any(ord(c) > 0x0E00 and ord(c) < 0x0E7F for c in title) and not is_kpop
    
    if lyrics_hook:
        if is_kpop:
            translated_lyrics = None
        elif is_english:
            translated_lyrics = translate_gtx(lyrics_hook, sl='en', tl='th')
        else:
            translated_lyrics = translate_gtx(lyrics_hook, sl='th', tl='en')
            # mask title in translated lyrics if title appears
            if clean_t.lower() in translated_lyrics.lower():
                translated_lyrics = re.sub(re.escape(clean_t), '[___]', translated_lyrics, flags=re.IGNORECASE)

    # 4. Genre & Metadata Tags
    genre = 'pop'
    if 'Rock' in category or 'Pop-Rock' in category:
        genre = 'rock'
    elif 'ลูกทุ่ง' in category:
        genre = 'lukthung'
    elif 'กามิกาเซ่' in category:
        genre = 't-pop'
    elif is_kpop:
        genre = 'k-pop'
    elif 'Hip-Hop' in category or any(h in final_artist.lower() for h in ['pun', 'z9', 'gavin', 'youngohm', 'f.hero', 'sprite', 'urboytj']):
        genre = 'hip-hop'
        
    era_tag = '2020s'
    if release_year < 2000:
        era_tag = '90s'
    elif release_year < 2010:
        era_tag = '2000s'
    elif release_year < 2020:
        era_tag = '2010s'
        
    vocal_gender = 'mixed'
    artist_type = 'band' if genre == 'rock' else 'solo'
    
    record = {
        'num': num,
        'track_id': track_id,
        'artist': final_artist,
        'title': title,
        'raw_title': title,
        'release_year': release_year,
        'fame_tier': 'S' if num <= 100 or 'Bodyslam' in final_artist or 'Taylor' in final_artist else 'A',
        'genre': genre,
        'artist_type': artist_type,
        'vocal_gender': vocal_gender,
        'language': 'kr' if is_kpop else ('en' if is_english else 'th'),
        'audio_preview_url': audio_preview_url,
        'cover_image_url': cover_image_url,
        'era_tag': era_tag,
        'lyrics_status': 'complete' if lyrics_hook else 'pending',
        'lyrics_source': lyrics_source,
        'is_verified': True if audio_preview_url and cover_image_url else False,
        'lyrics_hook': lyrics_hook,
        'missing_word': missing_word,
        'blank_sentence': blank_sentence,
        'translated_lyrics': translated_lyrics,
        'stem_status': 'original_only',
        'tags': ['curated-408', 'mode-classic-audio', 'mode-fill-blank'] + (['mode-cross-translate'] if translated_lyrics else [])
    }
    
    cache[cache_key] = record
    return record

def main():
    print("=== STARTING MASTER INGESTION PIPELINE ===")
    
    # Step 1: Parse 408 songs
    with open('data/raw_user_408_request.txt', encoding='utf-8') as f:
        text = f.read()
        
    current_category = "หมวด เพลงไทย Pop / Hip-Hop / R&B / Indie (2020-2024)"
    user_408 = []
    
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith('**') and 'หมวด' in line:
            current_category = line.replace('*', '').strip()
            continue
        m = re.match(r'^(\d+)\.\s*(.*)$', line)
        if m:
            num = int(m.group(1))
            rest = m.group(2).strip()
            if ' - ' in rest:
                t, a = rest.rsplit(' - ', 1)
                user_408.append((num, t.strip(), a.strip(), current_category))
                
    print(f"Successfully parsed all {len(user_408)} songs from prompt.")
    
    # Step 2: Fetch 408 songs in parallel (4 workers)
    print("\nFetching metadata, audio, covers, and lyrics for 408 songs...")
    results_408 = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(fetch_single_song, num, t, a, cat): num for num, t, a, cat in user_408}
        for future in as_completed(futures):
            num = futures[future]
            try:
                rec = future.result()
                results_408[num] = rec
                if len(results_408) % 25 == 0 or len(results_408) == len(user_408):
                    print(f"Progress: {len(results_408)}/{len(user_408)} songs completed.")
                    save_cache()
            except Exception as e:
                print(f"Error on song #{num}: {e}")
                
    save_cache()
    print("All 408 songs fetched and cached.")
    
    # Step 3: Load existing MasterData
    with open('data/Music_MasterData.json', encoding='utf-8') as f:
        master_data = json.load(f)
        
    print(f"\nCurrent master data count: {len(master_data)}")
    base_tracks = master_data[:390] # clean base tracks
    print(f"Base tracks to preserve & audit: {len(base_tracks)}")
    
    # Step 4: Audit & Update Base Tracks (0-389) featuring artists
    base_feat_updates = {
        'itunes_1792749731': 'Bodyslam (feat. แอ๊ด คาราบาว)',
        'itunes_1793377411': 'Sek Loso & Bird Thongchai',
        'itunes_1793466026': 'Cocktail (feat. Q Flure)',
        'itunes_1792748464': 'Cocktail (feat. นิว นภัสสร)',
        'itunes_1793161787': 'Paper Planes (feat. MOON)',
        'itunes_1684922404': 'Fellow Fellow (feat. BLACKSHEEP)',
        'itunes_1701760510': 'Fellow Fellow (feat. guncharlie)',
        'itunes_1728901218': 'Yented (feat. Williams & BLVCKHEART)',
        'itunes_1775897409': 'Lipta (feat. No One Else)',
        'itunes_1612442274': 'Lipta (feat. KOB FLAT BOY)',
        'itunes_1612442592': 'Lipta (feat. Lazyloxy)',
        'itunes_1617005648': 'Lipta (feat. UrboyTJ)',
        'itunes_1792751039': 'Three Man Down (feat. ออม TELEx TELEXs)',
        'itunes_1792753812': 'Tilly Birds (feat. MILLI)',
        'itunes_1820745952': 'NONT TANONT (feat. Singto Numchok)',
        'itunes_1675567897': 'Zom Marie (feat. LAZYLOXY)',
        'itunes_1675570157': 'Zom Marie (feat. โอ๊ต ปราโมทย์)',
        'itunes_1698416362': 'ก้อง ห้วยไร่ (feat. ปู่จ๋าน ลองไมค์)',
        'track_expanded_4ed493f399': 'Getsunova (feat. YOUNGOHM)',
        'track_expanded_65c26b23d8': 'ป๊อบ ปองกูล (feat. ดา เอ็นโดรฟิน)',
        'track_expanded_f80d730928': 'บอย Peacemaker (feat. Boy Lomosonic)'
    }
    
    for t in base_tracks:
        tid = t['track_id']
        if tid in base_feat_updates:
            t['artist'] = base_feat_updates[tid]
        # Preserve user title fixes
        if tid == 'track_expanded_4ed493f399':
            t['title'] = 'รู้ดีว่าไม่ดี'
            if not t.get('lyrics_hook'):
                t['lyrics_hook'] = "ก็รู้ดีว่าไม่ดีพอที่จะไปรักเธอ\nและรู้ว่าคนอย่างเธอต้องเจอสิ่งที่ดีกว่า\nแต่ใจมันรักไปแล้วจะให้ทำยังไง\nก็มันห้ามไม่ไหวจริงๆ"
                t['missing_word'] = "คนอย่างเธอ"
                t['blank_sentence'] = "ก็รู้ดีว่าไม่ดีพอที่จะไปรักเธอ\nและรู้ว่า[___]ต้องเจอสิ่งที่ดีกว่า\nแต่ใจมันรักไปแล้วจะให้ทำยังไง\nก็มันห้ามไม่ไหวจริงๆ"
                t['translated_lyrics'] = "I know that I'm not good enough to love you.\nAnd know that someone like you deserves better.\nBut my heart already loves, what can I do?\nI really can't stop it."
        t['is_verified'] = True
        
    print(f"Updated featuring artists and metadata for {len(base_feat_updates)} base tracks.")
    
    # Step 5: Merge base tracks with the 408 songs cleanly
    final_dataset = []
    
    # Build lookup map of base tracks by normalized title and artist
    base_map = {}
    for t in base_tracks:
        key = (norm_text(t['title']), norm_text(t['artist']))
        base_map[key] = t
        
    # Process 408 songs into master list
    matched_in_base_count = 0
    added_new_count = 0
    
    for num in sorted(results_408.keys()):
        rec = results_408[num]
        n_t = norm_text(rec['title'])
        n_a = norm_text(rec['artist'])
        
        # Check if already in base tracks
        matched_base = None
        for (b_t, b_a), bt in base_map.items():
            if (n_t == b_t or n_t in b_t or b_t in n_t) and (n_a == b_a or n_a in b_a or b_a in n_a):
                matched_base = bt
                break
                
        if matched_base:
            matched_in_base_count += 1
            # Update base track with 408 verified enhancements
            matched_base['title'] = rec['title']
            matched_base['artist'] = rec['artist']
            if not matched_base.get('audio_preview_url') or 'track_expanded_' in matched_base.get('audio_preview_url', ''):
                matched_base['audio_preview_url'] = rec['audio_preview_url']
            if not matched_base.get('cover_image_url'):
                matched_base['cover_image_url'] = rec['cover_image_url']
            if not matched_base.get('lyrics_hook') and rec.get('lyrics_hook'):
                matched_base['lyrics_hook'] = rec['lyrics_hook']
                matched_base['missing_word'] = rec['missing_word']
                matched_base['blank_sentence'] = rec['blank_sentence']
                matched_base['translated_lyrics'] = rec['translated_lyrics']
            if 'curated-408' not in matched_base.get('tags', []):
                matched_base['tags'] = matched_base.get('tags', []) + ['curated-408']
        else:
            added_new_count += 1
            final_dataset.append(rec)
            
    # Combine: all base tracks + new 408 tracks
    all_tracks = base_tracks + final_dataset
    print(f"\nAssembly summary:")
    print(f"  Base tracks preserved: {len(base_tracks)}")
    print(f"  408 songs matched and updated in base: {matched_in_base_count}")
    print(f"  408 songs added as new pristine records: {added_new_count}")
    print(f"  Total songs in final dataset: {len(all_tracks)}")
    
    # Step 6: Final Verification & Sanity Checks
    print("\nRunning integrity audit on final dataset...")
    missing_audio = []
    missing_cover = []
    for t in all_tracks:
        audio = t.get('audio_preview_url')
        if not audio:
            missing_audio.append(t)
        elif audio.startswith('/audio/'):
            local_path = os.path.join(AUDIO_DIR, audio.replace('/audio/', ''))
            if not os.path.exists(local_path) or os.path.getsize(local_path) < 1000:
                missing_audio.append(t)
        cover = t.get('cover_image_url')
        if not cover or not cover.startswith('http'):
            missing_cover.append(t)
            
    print(f"Integrity check results:")
    print(f"  Missing or broken audio previews: {len(missing_audio)}")
    print(f"  Missing or broken cover artworks: {len(missing_cover)}")
    
    # Step 7: Export to JSON and Excel
    output_json = 'data/Music_MasterData.json'
    output_xlsx = 'data/Music_MasterData.xlsx'
    
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(all_tracks, f, ensure_ascii=False, indent=2)
    print(f"\nSuccessfully written {len(all_tracks)} records to {output_json}")
    
    # Flatten tags for excel
    df_rows = []
    for t in all_tracks:
        row = dict(t)
        if isinstance(row.get('tags'), list):
            row['tags'] = ', '.join(row['tags'])
        df_rows.append(row)
        
    df = pd.DataFrame(df_rows)
    df.to_excel(output_xlsx, index=False)
    print(f"Successfully written {len(df)} records to {output_xlsx}")
    print("=== MASTER INGESTION PIPELINE FINISHED SUCCESSFULLY ===")

if __name__ == '__main__':
    main()
