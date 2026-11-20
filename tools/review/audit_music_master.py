#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit the EXISTING music master (data/Music_MasterData.json) against live iTunes + LRCLIB.

  python tools/review/audit_music_master.py          # network (resumable) + report
-> data/expansion/audit/music_master_audit.json   {track_id: {sev, issues[], itunes{}, lrclib{}}}

sev: high (almost surely wrong song/version) | mid (check by ear) | low (cosmetic) | ok
"""
import difflib
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_music as vm  # noqa: E402
from verify_music import norm, HARD, COMP, soft_marker, lyric_lines, lrclib_match, audio_ok  # noqa: E402

ROOT = vm.ROOT
OUT = os.path.join(ROOT, "data", "expansion", "audit")
CACHE = os.path.join(ROOT, "tools", "expansion", "cache", "audit_music_master.json")
UA = vm.UA


def jget(url):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            import time; time.sleep(2 * (a + 1))
    return {}


IT_CACHE = os.path.join(ROOT, "tools", "expansion", "cache", "audit_itunes_lookup.json")


def itunes_lookup(ids):
    import time
    found = json.load(open(IT_CACHE, encoding="utf-8")) if os.path.exists(IT_CACHE) else {}
    for country in ("th", "us"):
        need = [i for i in ids if i not in found]
        for k in range(0, len(need), 20):
            chunk = need[k:k + 20]
            for attempt in range(4):
                d = jget("https://itunes.apple.com/lookup?country=%s&id=%s" % (country, ",".join(chunk)))
                if d.get("results") is not None and (d.get("resultCount") or 0) > 0:
                    break
                time.sleep(15)  # likely rate-limited
            for r in d.get("results", []):
                if r.get("trackId"):
                    found[str(r["trackId"])] = r
            json.dump(found, open(IT_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            time.sleep(4)
    # still missing: one by one (really removed?)
    for i in [i for i in ids if i not in found][:40]:
        for country in ("th", "us"):
            d = jget("https://itunes.apple.com/lookup?country=%s&id=%s" % (country, i))
            if d.get("results"):
                found[i] = d["results"][0]; break
            time.sleep(3)
    json.dump(found, open(IT_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return found


SR_CACHE = os.path.join(ROOT, "tools", "expansion", "cache", "audit_itunes_search.json")


def itunes_search_missing(rows):
    """master rows whose id is not an iTunes trackId (track_expanded_*): find the iTunes row by artist+title"""
    import time
    cache = json.load(open(SR_CACHE, encoding="utf-8")) if os.path.exists(SR_CACHE) else {}
    for n, r in enumerate(rows):
        tid = r["track_id"]
        if tid in cache and cache[tid] is not None:
            continue
        q = urllib.parse.urlencode({"term": r["artist"] + " " + r["title"], "entity": "song", "country": "th", "limit": 8})
        d = {}
        for a in range(4):
            d = jget("https://itunes.apple.com/search?" + q)
            if d.get("resultCount") is not None and d.get("results") is not None and d != {}:
                break
            time.sleep(15)
        best = None
        for x in d.get("results", []):
            same_t = base(x.get("trackName", "")) == base(r["title"]) or base(r["title"]) in base(x.get("trackName", ""))
            same_p = (x.get("previewUrl") or "") == r["audio_preview_url"]
            same_a = norm(r["artist"]) in norm(x.get("artistName", "")) or norm(x.get("artistName", "")) in norm(r["artist"])
            sc = (4 if same_p else 0) + (2 if same_t else 0) + (1 if same_a else 0)
            if same_t and (same_a or same_p) and (not best or sc > best[0]):
                best = (sc, x)
        cache[tid] = best[1] if best else {}
        if n % 10 == 0:
            json.dump(cache, open(SR_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            print("  search", n, "/", len(rows), flush=True)
        time.sleep(3.5)
    json.dump(cache, open(SR_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return cache


def base(t):
    return norm(re.sub(r"[\(\[].*?[\)\]]", "", t))


def main():
    master = json.load(open(os.path.join(ROOT, "data", "Music_MasterData.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    cache = {}
    if os.path.exists(CACHE):
        cache = json.load(open(CACHE, encoding="utf-8"))
    ids = [r["track_id"].replace("itunes_", "") for r in master if re.fullmatch(r"itunes_\d+", r["track_id"])]
    print("itunes lookup", len(ids), flush=True)
    it = itunes_lookup(ids)
    print("found", len(it), flush=True)
    sr = itunes_search_missing([r for r in master if not re.fullmatch(r"itunes_\d+", r["track_id"])])
    for r in master:
        if r["track_id"] in sr and sr[r["track_id"]]:
            it[r["track_id"].replace("itunes_", "")] = sr[r["track_id"]]
    print("search matched", sum(1 for v in sr.values() if v), "of", len(sr), flush=True)

    def work(r):
        tid = r["track_id"]
        if tid in cache:
            return
        row = it.get(tid.replace("itunes_", ""))
        m = {"audio": False, "lrc": {"how": "none"}}
        if row:
            dur = round((row.get("trackTimeMillis") or 0) / 1000)
            m["audio"] = audio_ok(row.get("previewUrl") or r["audio_preview_url"])
            m["audio_rec"] = audio_ok(r["audio_preview_url"])
            if dur:
                m["lrc"] = lrclib_match(row["artistName"], row["trackName"], row.get("collectionName", ""), dur)
            m["dur"] = dur
        cache[tid] = m

    with ThreadPoolExecutor(max_workers=10) as ex:
        list(ex.map(work, master))
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)

    titles = {}
    for r in master:
        titles.setdefault(base(r["title"]), set()).add(r["artist"])
    out = {}
    for r in master:
        tid = r["track_id"]
        row = it.get(tid.replace("itunes_", ""))
        c = cache.get(tid, {})
        bad, mid, low = [], [], []
        if not row:
            (mid if not re.fullmatch(r"itunes_\d+", tid) else bad).append("ค้นหาเพลงนี้ใน iTunes ไม่เจอ (ยืนยันศิลปิน/ชื่อเพลงกับ iTunes ไม่ได้)" if not re.fullmatch(r"itunes_\d+", tid) else "ไม่พบ trackId นี้ใน iTunes แล้ว (เพลงถูกถอด/เปลี่ยนรหัส)")
        else:
            tn, an, cn = row.get("trackName", ""), row.get("artistName", ""), row.get("collectionName", "")
            if not re.fullmatch(r"itunes_\d+", tid) and (row.get("previewUrl") or "") != r["audio_preview_url"]:
                mid.append("ไม่พบพรีวิวเดียวกันกับ iTunes (ลิงก์เสียงใน master อาจเป็นของเพลงอื่น/เวอร์ชันอื่น)")
            if HARD.search(tn):
                bad.append("ชื่อเพลงใน iTunes มีคำว่า cover/remix/karaoke/instrumental ฯลฯ: %s | %s" % (tn, cn))
            elif HARD.search(cn):
                mid.append("อัลบั้มใน iTunes เป็นชุด remix/cover (เพลงอาจเป็นต้นฉบับที่รวมอยู่ในชุดนั้น): %s | %s" % (tn, cn))
            sm = soft_marker(tn) or soft_marker(cn)
            if sm:
                mid.append("เวอร์ชันพิเศษ (%s): %s | %s" % (sm, tn, cn))
            if COMP.search(cn):
                low.append("อัลบั้มเป็นแนวรวมเพลง: " + cn)
            if base(tn) != base(r["raw_title"]) and base(tn) != base(r["title"]):
                mid.append("ชื่อเพลงต่างจาก iTunes: record=%r iTunes=%r" % (r["title"], tn))
            ar, an_n = norm(r["artist"]), norm(an)
            if ar not in an_n and an_n not in ar and not any(p and p in an_n for p in vm.credit_parts(r["artist"])):
                mid.append("ศิลปินต่างจาก iTunes: record=%r iTunes=%r" % (r["artist"], an))
            if str(r.get("release_year")) and row.get("releaseDate"):
                y = int(row["releaseDate"][:4])
                if abs(y - int(r["release_year"])) > 1:
                    low.append("ปีต่างจาก iTunes: record=%s iTunes=%s (อาจเป็นเพลงรีลีส/อัลบั้มรวม)" % (r["release_year"], y))
            if not c.get("audio_rec"):
                bad.append("ลิงก์เสียงใน master เล่นไม่ได้")
            lr = c.get("lrc", {})
            if lr.get("how") in ("get", "search"):
                a, b = lyric_lines(r.get("lyrics_hook", "")), lyric_lines(lr["lyrics"])
                contain = len(a & b) / max(1, len(a))
                if contain < 0.6:
                    na, nb = norm(r.get("lyrics_hook", "")), norm(lr["lyrics"])[:3000]
                    ratio = difflib.SequenceMatcher(None, na, nb[:max(len(na) * 3, 400)], autojunk=False).ratio()
                    if max(contain, ratio) < 0.25:
                        bad.append("ท่อนฮุกไม่ตรงเนื้อเพลงจริงของไฟล์ความยาวเดียวกัน (ตรง %.0f%%)" % (100 * max(contain, ratio)))
                    else:
                        mid.append("ท่อนฮุกตรงเนื้อเพลงจริงบางส่วน (%.0f%%)" % (100 * max(contain, ratio)))
            else:
                low.append("หาเนื้อเพลงเทียบใน LRCLIB ไม่ได้ (เช็กด้วยหูเท่านั้น)")
        others = titles.get(base(r["title"]), set()) - {r["artist"]}
        if others and len(base(r["title"])) > 3:
            mid.append("ชื่อเดียวกับเพลงของศิลปินอื่นใน master: " + ", ".join(sorted(others)) + " (อาจเป็นคนละเพลง/คัฟเวอร์)")
        if not (r.get("lyrics_hook") or "").strip():
            bad.append("ไม่มีท่อนเนื้อเพลง")
        if not (r.get("translated_lyrics") or "").strip() and r.get("language") not in ("en",):
            low.append("ไม่มีคำแปล")
        sev = "high" if bad else ("mid" if mid else ("low" if low else "ok"))
        out[tid] = {"sev": sev, "issues": bad + mid + low, "n_bad": len(bad),
                    "itunes_title": (row or {}).get("trackName"), "itunes_artist": (row or {}).get("artistName"),
                    "album": (row or {}).get("collectionName"), "itunes_url": (row or {}).get("trackViewUrl"),
                    "lrclib_how": c.get("lrc", {}).get("how")}
    json.dump(out, open(os.path.join(OUT, "music_master_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(v["sev"] for v in out.values()))
    cnt = Counter(re.sub(r"[:(=].*", "", i)[:40] for v in out.values() for i in v["issues"])
    for k, v in cnt.most_common(15):
        print(" ", v, k)


if __name__ == "__main__":
    main()
