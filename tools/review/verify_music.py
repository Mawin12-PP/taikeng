#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify that every music candidate is ONE real, original song: artist == title == lyrics == audio.

  python tools/review/verify_music.py offline   # metadata checks, no network
  python tools/review/verify_music.py net       # LRCLIB duration-exact match + audio reachability (resumable)
  python tools/review/verify_music.py report    # merge -> data/expansion/music_verify_report.json + summary

Evidence per song (all must hold for status=pass):
  1. iTunes row for the trackId exists; track/preview in the record equal the iTunes row.
  2. Artist credit is exactly the seed artist (not "X Tribute Band", not another act with the same word).
  3. Title/album carry no cover / remix / karaoke / instrumental / tribute / sped-up ... marker (hard);
     live / acoustic / remaster / version marker -> review (soft).
  4. Same title under a different artist elsewhere (candidates + master) -> review (possible cover).
  5. LRCLIB record found with SAME title and duration within 2.5 s of the iTunes track length
     (same recording, not just same title) and its lyrics match the lyrics stored in the candidate.
  6. Every lyric_sections line exists in those lyrics.
  7. Audio preview URL answers with audio/*.
Audio is not transcribed: the preview belongs to the iTunes trackId, and the lyrics belong to the LRCLIB
recording whose length equals that trackId's length.
"""
import difflib
import json
import os
import re
import sys
import time
import threading
import urllib.parse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "expansion"))
from lyric_sections import norm  # noqa: E402

EXP = os.path.join(ROOT, "data", "expansion")
CACHE = os.path.join(ROOT, "tools", "expansion", "cache")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (personal trivia game verification)"}
THAI = re.compile(r"[฀-๿]")
LATIN = re.compile(r"[A-Za-z]")
KOREAN = re.compile(r"[가-힣]")

HARD = re.compile(
    r"\b(covers?|covered|remix(es|ed)?|re-?mix|karaoke|instrumental|inst\.?|tribute|sped[ -]?up|slowed|reverb|"
    r"lo-?fi|8-?bit|nightcore|lullaby|originally (performed|by)|made famous|in the style of|"
    r"backing track|off vocal|music box|piano version|orchestral|bootleg|mashup|cover version|"
    r"stripped version|a cappella|acapella|vocal version|dj mix|club mix|extended mix|radio edit)\b"
    r"|คาราโอเกะ|รีมิกซ์|ร้องใหม่|บรรเลง|เวอร์ชั่นเด็ก|คัฟเวอร์|ออฟโวคอล|มิวสิคบ็อกซ์",
    re.I)
SOFT = re.compile(
    r"\b(live|acoustic|unplugged|remaster(ed)?|version|ver\.?|demo|edit|mix|rework|reprise|session|"
    r"soundtrack|re-?record(ed)?|new version|reimagined|rearranged)\b", re.I)
# Thai has no word boundaries ("สด" lives inside "สดใส"): Thai version markers only count inside (...) / [...] / after " - "
SOFT_TH = re.compile(r"ไลฟ์|สด|อคูสติก|เวอร์ชั่น|เวอร์ชัน|ธีม|เพลงประกอบ|ใหม่")
TH_TAIL = re.compile(r"[\(\[]([^\)\]]*)[\)\]]|\s-\s(.+)$")
COMP = re.compile(r"\b(various artists|hits|best of|greatest|collection|compilation|top \d+|playlist|karaoke|tribute|"
                  r"cover|party|workout|ultimate|essential|anthology|หลากหลาย|รวมเพลง|รวมฮิต)\b", re.I)


def soft_marker(text):
    m = SOFT.search(text)
    if m:
        return m.group(0)
    for g in TH_TAIL.finditer(text):
        seg = g.group(1) or g.group(2) or ""
        t = SOFT_TH.search(seg)
        if t:
            return t.group(0)
    return None


def load(name):
    p = os.path.join(EXP, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def jload(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}


def itunes_index():
    idx = {}
    for rows in jload(os.path.join(CACHE, "itunes.json")).values():
        if isinstance(rows, list):
            for r in rows:
                if r.get("trackId"):
                    idx[str(r["trackId"])] = r
    return idx


def credit_parts(artist_name):
    s = re.sub(r"\b(feat\.?|ft\.?|featuring|with|x|and|vs\.?)\b", ",", artist_name, flags=re.I)
    return [norm(p) for p in re.split(r"[,&/+×]", s) if norm(p)]


def script_ok(lang, lyrics):
    th = len(THAI.findall(lyrics)); la = len(LATIN.findall(lyrics)); ko = len(KOREAN.findall(lyrics))
    tot = max(1, th + la + ko)
    if lang == "th":
        return th / tot >= 0.30
    if lang == "ko":
        return ko / tot >= 0.30 or th / tot >= 0.2 or la / tot >= 0.2
    if lang == "en":
        return la / tot >= 0.5
    return True


def lyric_lines(text):
    return {norm(l) for l in text.splitlines() if norm(l)}


def offline():
    cands = load("music_candidates.json")
    idx = itunes_index()
    lrc = jload(os.path.join(CACHE, "lrclib.json"))
    master = json.load(open(os.path.join(ROOT, "data", "Music_MasterData.json"), encoding="utf-8"))
    title_artists = {}
    for r in master:
        title_artists.setdefault(norm(re.sub(r"\(.*?\)", "", r["title"])), []).append(("master", r["artist"], r.get("release_year")))
    for r in cands:
        title_artists.setdefault(norm(re.sub(r"\(.*?\)", "", r["title"])), []).append(("cand", r["artist"], r.get("release_year")))
    out, seen = {}, {}
    for r in cands:
        tid = r["track_id"]
        bad, warn = [], []
        row = idx.get(tid.replace("itunes_", ""))
        if not row:
            out[tid] = {"bad": ["iTunes row not found in cache"], "warn": []}
            continue
        an, tn, cn = row.get("artistName", ""), row.get("trackName", ""), row.get("collectionName", "")
        if tn != r.get("raw_title"): bad.append(f"title differs from iTunes: {tn!r}")
        if row.get("previewUrl") != r.get("audio_preview_url"): bad.append("preview url differs from iTunes row")
        art = (row.get("artworkUrl100") or "").replace("100x100bb", "600x600bb")
        if art and art != r.get("cover_image_url"): warn.append("cover differs from iTunes artwork")
        if row.get("releaseDate", "")[:4] != str(r.get("release_year")): warn.append(f"year differs {row.get('releaseDate','')[:4]}")
        seed = norm(r["artist"])
        parts = credit_parts(an)
        if seed not in parts and norm(an) != seed:
            bad.append(f"artist credit is {an!r}, not {r['artist']!r}")
        elif len(parts) > 1 and parts[0] != seed:
            warn.append(f"seed artist not primary credit: {an!r}")
        if row.get("collectionArtistName") and norm(row["collectionArtistName"]) != norm(an):
            if "various" in row["collectionArtistName"].lower():
                warn.append("compilation album (Various Artists)")
            else:
                warn.append(f"album artist {row['collectionArtistName']!r} differs")
        for label, text in (("title", tn), ("album", cn)):
            m = HARD.search(text)
            if m:
                bad.append(f"{label} has marker {m.group(0)!r}: {text!r}")
            else:
                m = soft_marker(text)
                if m and not (label == "album" and m.lower() == "mix"):
                    warn.append(f"{label} has marker {m!r}: {text!r}")
        if COMP.search(cn) and not any("album has" in w for w in warn):
            warn.append(f"compilation-like album {cn!r}")
        if row.get("trackTimeMillis") and not (60000 <= row["trackTimeMillis"] <= 600000):
            warn.append(f"odd length {row['trackTimeMillis']//1000}s")
        key = norm(re.sub(r"\(.*?\)", "", r["title"]))
        others = [(w, a, y) for (w, a, y) in title_artists.get(key, []) if norm(a) != seed]
        if others:
            warn.append("same title also by " + ", ".join(f"{a} ({y})" for _, a, y in others[:3]))
        dk = seed + "|" + key
        if dk in seen: bad.append(f"duplicate of {seen[dk]}")
        else: seen[dk] = tid
        v = lrc.get(r.get("lyrics_cache_key", ""))
        ly = v.get("lyrics", "") if isinstance(v, dict) else ""
        if not ly:
            bad.append("lyrics missing in cache")
        else:
            nl = norm(ly)
            for lv in ("easy", "medium", "hard"):
                s = (r.get("lyric_sections") or {}).get(lv)
                if not s: bad.append(f"section {lv} missing"); continue
                miss = [l for l in s["lines"] if norm(l) not in nl]
                if miss: bad.append(f"section {lv} line not in lyrics: {miss[0][:30]!r}")
            if not script_ok(r.get("language", ""), ly):
                warn.append(f"language tag {r.get('language')!r} looks wrong for these lyrics (song itself may be fine)")
        out[tid] = {"bad": bad, "warn": warn, "itunes_artist": an, "itunes_title": tn, "album": cn,
                    "length": (row.get("trackTimeMillis") or 0) // 1000}
    json.dump(out, open(os.path.join(CACHE, "verify_offline.json"), "w", encoding="utf-8"), ensure_ascii=False)
    nb = sum(1 for v in out.values() if v["bad"]); nw = sum(1 for v in out.values() if v["warn"] and not v["bad"])
    print(f"offline: songs={len(out)} reject={nb} review-only={nw} clean={len(out)-nb-nw}")


_lock = threading.Lock()
_last = {"lrclib": 0.0}


def get_json(url, gap=0.25):
    for a in range(4):
        with _lock:
            w = gap - (time.time() - _last["lrclib"])
            _last["lrclib"] = time.time() + max(0, w)
        if w > 0: time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return json.loads(r.read().decode("utf-8")), 200
        except urllib.error.HTTPError as e:
            if e.code == 404: return None, 404
            time.sleep(8 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    return None, 0


def lrclib_match(an, tn, cn, dur):
    q = urllib.parse.urlencode({"artist_name": an, "track_name": tn, "album_name": cn, "duration": dur})
    got, st = get_json("https://lrclib.net/api/get?" + q)
    if got and got.get("plainLyrics"):
        return {"how": "get", "id": got.get("id"), "track": got.get("trackName"), "artist": got.get("artistName"),
                "dur": got.get("duration"), "lyrics": got["plainLyrics"]}
    q = urllib.parse.urlencode({"track_name": tn, "artist_name": an})
    res, st2 = get_json("https://lrclib.net/api/search?" + q)
    best = None
    for it in res or []:
        if not it.get("plainLyrics") or it.get("duration") is None: continue
        if abs(it["duration"] - dur) > 2.5: continue
        if norm(it.get("trackName", "")) != norm(tn) and norm(re.sub(r"\(.*?\)", "", it.get("trackName", ""))) != norm(re.sub(r"\(.*?\)", "", tn)): continue
        d = abs(it["duration"] - dur)
        if not best or d < best[0]: best = (d, it)
    if best:
        it = best[1]
        return {"how": "search", "id": it.get("id"), "track": it.get("trackName"), "artist": it.get("artistName"),
                "dur": it.get("duration"), "lyrics": it["plainLyrics"]}
    return {"how": "none", "http": [st, st2]}


def audio_ok(url):
    try:
        req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-1023"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status in (200, 206) and (r.headers.get("Content-Type") or "").startswith(("audio/", "video/", "application/octet"))
    except Exception:
        return False


def net(limit=None):
    cands = load("music_candidates.json")
    off = jload(os.path.join(CACHE, "verify_offline.json"))
    idx = itunes_index()
    path = os.path.join(CACHE, "verify_net.json")
    cache = jload(path)
    todo = [r for r in cands if r["track_id"] not in cache and not off.get(r["track_id"], {}).get("bad")]
    if limit: todo = todo[:limit]
    print(f"net: to check {len(todo)} (already {len(cache)})", flush=True)
    done = [0]

    def work(r):
        row = idx[r["track_id"].replace("itunes_", "")]
        dur = round((row.get("trackTimeMillis") or 0) / 1000)
        m = lrclib_match(row["artistName"], row["trackName"], row.get("collectionName", ""), dur) if dur else {"how": "none", "http": ["nodur"]}
        m["itunes_dur"] = dur
        m["audio"] = audio_ok(r["audio_preview_url"])
        with _lock:
            cache[r["track_id"]] = m
            done[0] += 1
            if done[0] % 50 == 0:
                json.dump(cache, open(path, "w", encoding="utf-8"), ensure_ascii=False)
                print(f"  {done[0]}/{len(todo)}", flush=True)

    with ThreadPoolExecutor(max_workers=12) as ex:
        list(ex.map(work, todo))
    json.dump(cache, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    print("net done", len(cache))


def report():
    cands = load("music_candidates.json")
    off = jload(os.path.join(CACHE, "verify_offline.json"))
    nt = jload(os.path.join(CACHE, "verify_net.json"))
    lrc = jload(os.path.join(CACHE, "lrclib.json"))
    rep, counts, reasons = {}, {"pass": 0, "review": 0, "reject": 0}, {}
    for r in cands:
        tid = r["track_id"]
        o = off.get(tid, {"bad": ["not checked offline"], "warn": []})
        bad, warn = list(o["bad"]), list(o["warn"])
        n = nt.get(tid)
        if not o["bad"]:
            if not n:
                bad.append("network check missing")
            else:
                if not n.get("audio"): bad.append("audio preview unreachable")
                if n["how"] == "none":
                    bad.append("no LRCLIB recording with same title and length (lyrics unverified)")
                else:
                    stored = (lrc.get(r["lyrics_cache_key"]) or {}).get("lyrics", "")
                    a, b = lyric_lines(stored), lyric_lines(n["lyrics"])
                    contain = len(a & b) / max(1, len(a))
                    na, nb = norm(stored)[:2500], norm(n["lyrics"])[:2500]
                    ratio = difflib.SequenceMatcher(None, na, nb, autojunk=False).ratio() if contain < 0.8 else 1.0
                    j = max(contain, ratio)
                    if j < 0.8:
                        bad.append(f"stored lyrics differ from duration-matched LRCLIB record (similarity {j:.2f})")
                    if abs((n["dur"] or 0) - n["itunes_dur"]) > 2.5:
                        bad.append("length mismatch")
                    if n["how"] == "search":
                        warn.append("LRCLIB matched by search+length")
                    if norm(n.get("artist", "")) != norm(r["artist"]) and norm(n.get("artist", "")) != norm(o.get("itunes_artist", "")):
                        warn.append(f"LRCLIB artist spelled {n.get('artist')!r}")
        minor = ("cover differs", "year differs", "LRCLIB artist spelled", "LRCLIB matched")
        status = "reject" if bad else ("review" if any(not w.startswith(minor) for w in warn) else "pass")
        counts[status] += 1
        for x in bad:
            k = re.sub(r"['\"].*", "", x)[:48]
            reasons[k] = reasons.get(k, 0) + 1
        rep[tid] = {"status": status, "bad": bad, "warn": warn, "artist": r["artist"], "title": r["title"],
                    "itunes_artist": o.get("itunes_artist"), "album": o.get("album"), "length": o.get("length"),
                    "audio": r["audio_preview_url"], "cover": r["cover_image_url"]}
    json.dump(rep, open(os.path.join(EXP, "music_verify_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(counts)
    for k, v in sorted(reasons.items(), key=lambda x: -x[1])[:15]: print(f"  {v:5d} {k}")


if __name__ == "__main__":
    {"offline": offline, "net": lambda: net(int(sys.argv[2]) if len(sys.argv) > 2 else None), "report": report}[sys.argv[1]]()
