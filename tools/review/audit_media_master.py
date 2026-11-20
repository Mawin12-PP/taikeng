#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit the EXISTING picture / logo / landmark masters (and light checks on the other categories).

  python tools/review/audit_media_master.py
-> data/expansion/audit/{picture,logo,landmark,other}_master_audit.json

Evidence: Wikimedia Commons file page (description + categories + size) must mention the answer.
A picture whose Commons file/description/categories never mention the answer (or any alias) is flagged 'suspect'.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "expansion", "audit")
CACHE = os.path.join(ROOT, "tools", "expansion", "cache", "audit_media_master.json")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (personal trivia game verification)"}
os.makedirs(OUT, exist_ok=True)

_cache = {}
if os.path.exists(CACHE):
    _cache = json.load(open(CACHE, encoding="utf-8"))


def save_cache():
    json.dump(_cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)


def file_title(url):
    u = urllib.parse.unquote(url)
    m = re.search(r"/commons/thumb/\w/\w\w/(.+?)/\d+px-", u) or re.search(r"/commons/\w/\w\w/([^/?]+)$", u)
    return m.group(1) if m else None


def http_ok(url):
    k = "http:" + url
    if k in _cache and _cache[k][0] not in (429, 0):
        return _cache[k]
    res = None
    time.sleep(0.3)
    for a in range(2):
        try:
            req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-2047"})
            with urllib.request.urlopen(req, timeout=25) as r:
                res = [r.status, (r.headers.get("Content-Type") or "")]
                break
        except urllib.error.HTTPError as e:
            res = [e.code, ""]
            if e.code == 429:
                time.sleep(6); continue
            break
        except Exception as e:
            res = [0, str(e)[:30]]
            time.sleep(2)
    _cache[k] = res
    return res


def commons_info(titles):
    need = [t for t in titles if t and ("ci:" + t) not in _cache]
    for i in range(0, len(need), 40):
        chunk = need[i:i + 40]
        q = {"action": "query", "format": "json", "prop": "imageinfo|categories", "iiprop": "extmetadata|size|mime",
             "cllimit": "max", "titles": "|".join("File:" + t.replace("_", " ") for t in chunk)}
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q)
        d = {}
        for a in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                    d = json.loads(r.read().decode("utf-8")); break
            except Exception:
                time.sleep(3 * (a + 1))
        by = {}
        for p in (d.get("query", {}).get("pages") or {}).values():
            by[p.get("title", "").replace("File:", "").replace(" ", "_")] = p
        for t in chunk:
            p = by.get(t.replace(" ", "_"))
            if not p or "missing" in p:
                _cache["ci:" + t] = {"missing": True}
                continue
            ii = (p.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata") or {}
            strip = lambda s: re.sub(r"<[^>]+>", " ", s or "")
            _cache["ci:" + t] = {
                "desc": strip((em.get("ImageDescription") or {}).get("value"))[:600],
                "obj": strip((em.get("ObjectName") or {}).get("value")),
                "cats": [c["title"].replace("Category:", "") for c in p.get("categories", [])],
                "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime")}
        save_cache()
    return {t: _cache.get("ci:" + t) for t in titles if t}


def norm(s):
    return re.sub(r"[^a-z0-9฀-๿가-힯]+", " ", (s or "").lower()).strip()


STOP = {"the", "and", "of", "a", "an", "in", "de", "la", "le", "el", "for", "to", "group", "company", "co", "ltd",
        "inc", "corp", "corporation", "limited", "logo", "svg", "png", "jpg", "file", "image", "photo", "new", "old"}


def toks(text):
    return {w for w in norm(text).split() if len(w) >= 3 and w not in STOP}


def latin_names(answer, aliases=""):
    """latin words from '(English)' part + latin aliases"""
    s = answer + " , " + aliases
    return toks(" ".join(re.findall(r"[A-Za-z0-9'&.\- ]{3,}", s)))


def check_text(info, fname, names):
    """True if Commons filename/description/categories mention any answer token"""
    blob = norm(" ".join([fname or "", (info or {}).get("desc", ""), (info or {}).get("obj", ""), " ".join((info or {}).get("cats", []))]))
    bt = set(blob.split())
    hits = [n for n in names if n in bt or (len(n) >= 5 and n in blob)]
    return hits


WEB = os.path.join(ROOT, "lenlearn-web", "public", "data")


def webj(n):
    return json.load(open(os.path.join(WEB, n + ".json"), encoding="utf-8"))


def run_http(urls):
    with ThreadPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(http_ok, urls))
    save_cache()
    return dict(zip(urls, res))


# --------------------------------------------------------------------- picture
def audit_picture():
    P = json.load(open(os.path.join(DATA, "Picture_MasterData.json"), encoding="utf-8"))
    eff = {x["id"]: x["img"] for x in webj("pictures")}   # the image the game really shows
    for r in P:
        r["master_url"] = r["image_url"]; r["image_url"] = eff.get(r["image_id"]) or ""
    names = {r["image_id"]: latin_names(r["answer_name"], r.get("accept_aliases", "")) for r in P}
    fns = {r["image_id"]: file_title(r["image_url"]) for r in P}
    info = commons_info(list(fns.values()))
    http = run_http([r["image_url"] for r in P if r["image_url"]])
    img_count = Counter(r["image_url"] for r in P)
    out = {}
    for r in P:
        i = r["image_id"]; ci = info.get(fns[i]); bad, mid, low = [], [], []
        st = http.get(r["image_url"])
        if not r["image_url"]:
            bad.append("ไม่มีรูปที่ใช้ได้เลย (ลิงก์ใน master เสีย และยังไม่มีรูปแทน) → เกมไม่เอาข้อนี้มาเล่น")
        elif not st or st[0] not in (200, 206, 429):
            bad.append("รูปเปิดไม่ได้ (HTTP %s)" % (st[0] if st else "?"))
        if ci and ci.get("missing"):
            bad.append("ไฟล์ภาพไม่มีใน Commons แล้ว")
        elif ci:
            hits = check_text(ci, fns[i], names[i])
            if not hits:
                mid.append("ชื่อไฟล์/คำอธิบาย/หมวดใน Commons ไม่มีคำว่า '%s' เลย → รูปอาจไม่ใช่ของจริง (file: %s)" % (
                    r["answer_name"].split("(")[-1].strip(") ") or r["answer_name"], fns[i]))
            if ci.get("w") and min(ci["w"], ci["h"] or 9999) < 400:
                low.append("รูปเล็ก %sx%s" % (ci["w"], ci["h"]))
            if (ci.get("mime") or "").endswith("svg+xml"):
                low.append("เป็นไฟล์ SVG/กราฟิก ไม่ใช่รูปถ่าย")
        else:
            mid.append("อ่านข้อมูลไฟล์จาก Commons ไม่ได้")
        if img_count[r["image_url"]] > 1:
            bad.append("ใช้รูปเดียวกับข้ออื่น")
        if r["image_url"] != r["master_url"] and r["image_url"]:
            low.append("รูปใน master ต่างจากรูปที่เกมใช้จริง (master เป็นลิงก์เก่า)")
        sev = "high" if bad else ("mid" if mid else ("low" if low else "ok"))
        out[i] = {"sev": sev, "issues": bad + mid + low, "file": fns[i], "img": r["image_url"], "cats": (ci or {}).get("cats", [])[:6],
                  "desc": (ci or {}).get("desc", "")[:200]}
    json.dump(out, open(os.path.join(OUT, "picture_master_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("picture", Counter(v["sev"] for v in out.values()))


# ------------------------------------------------------------------------ logo
def audit_logo():
    L = json.load(open(os.path.join(DATA, "Logo_MasterData.json"), encoding="utf-8"))
    eff = {x["id"]: x["url"] for x in webj("logos")}
    for r in L:
        r["logo_url"] = eff.get(r["id"]) or r["logo_url"]
    names = {r["id"]: toks(r["brand_name"]) for r in L}
    fns = {r["id"]: file_title(r["logo_url"]) for r in L}
    info = commons_info(list(fns.values()))
    http = run_http([r["logo_url"] for r in L])
    seen = {}
    for r in L:
        seen.setdefault(norm(r["brand_name"]), []).append(r["id"])
    out = {}
    for r in L:
        i = r["id"]; ci = info.get(fns[i]); bad, mid, low = [], [], []
        st = http[r["logo_url"]]
        if not st or st[0] not in (200, 206, 429):
            bad.append("รูปโลโก้เปิดไม่ได้ (HTTP %s)" % (st[0] if st else "?"))
        if ci and ci.get("missing"):
            bad.append("ไฟล์ไม่มีใน Commons แล้ว")
        elif ci:
            if not check_text(ci, fns[i], names[i]):
                mid.append("ไฟล์ '%s' ไม่มีชื่อแบรนด์ '%s' ในชื่อ/คำอธิบาย/หมวด → อาจเป็นโลโก้ผิดแบรนด์" % (fns[i], r["brand_name"]))
        elif fns[i]:
            mid.append("อ่านข้อมูลไฟล์ไม่ได้")
        d = seen[norm(r["brand_name"])]
        if len(d) > 1:
            bad.append("ชื่อแบรนด์ซ้ำกับ " + ", ".join(x for x in d if x != i))
        if re.search(r"wordmark|text|typeface|lettering", (fns[i] or ""), re.I):
            low.append("น่าจะเป็นโลโก้ตัวหนังสืออย่างเดียว (ทายยาก/ไม่ชัด)")
        sev = "high" if bad else ("mid" if mid else ("low" if low else "ok"))
        out[i] = {"sev": sev, "issues": bad + mid + low, "file": fns[i], "img": r["logo_url"], "cats": (ci or {}).get("cats", [])[:5]}
    json.dump(out, open(os.path.join(OUT, "logo_master_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("logo", Counter(v["sev"] for v in out.values()))


# -------------------------------------------------------------------- landmark
def audit_landmark():
    G = json.load(open(os.path.join(DATA, "Geography_MasterData.json"), encoding="utf-8"))
    LM = [g for g in G if g["type"] in ("thai_landmark", "world_landmark")]
    eff = {x["id"]: x["photo"] for x in webj("landmarks")}
    eff.update({x["id"]: x["photo"] for x in webj("thai-landmarks")})
    for g in LM:
        g["media_urls"] = {"photo": eff.get(g["code"]) or ""}
    names = {g["code"]: toks(g["name_en"]) for g in LM}
    fns = {g["code"]: file_title(g["media_urls"].get("photo") or "") for g in LM}
    info = commons_info(list(fns.values()))
    http = run_http([g["media_urls"].get("photo") for g in LM if g["media_urls"].get("photo")])
    seen = Counter(norm(g["name_en"]) for g in LM)
    urls = Counter(g["media_urls"].get("photo") for g in LM)
    out = {}
    for g in LM:
        c = g["code"]; url = g["media_urls"].get("photo"); bad, mid, low = [], [], []
        if not url:
            bad.append("ไม่มีรูปที่ใช้ได้ (ลิงก์ใน master เสีย และยังไม่มีรูปแทน) → เกมไม่เอาสถานที่นี้มาเล่น")
        else:
            st = http.get(url)
            if not st or st[0] not in (200, 206, 429):
                bad.append("รูปเปิดไม่ได้ (HTTP %s)" % (st[0] if st else "?"))
            ci = info.get(fns[c])
            if ci and ci.get("missing"):
                bad.append("ไฟล์ไม่มีใน Commons แล้ว")
            elif ci and not check_text(ci, fns[c], names[c]):
                mid.append("ชื่อไฟล์/คำอธิบาย/หมวดไม่มีชื่อสถานที่ '%s' → รูปอาจเป็นที่อื่น (file: %s)" % (g["name_en"], fns[c]))
            if urls[url] > 1:
                bad.append("ใช้รูปเดียวกับสถานที่อื่น")
        if seen[norm(g["name_en"])] > 1:
            bad.append("ชื่อสถานที่ซ้ำ")
        if not g.get("latitude") or not g.get("longitude"):
            mid.append("ไม่มีพิกัด")
        if not any(t.endswith("-diff") for t in g.get("tags", [])) and g["type"] == "world_landmark":
            low.append("ยังไม่มีป้ายความยาก")
        sev = "high" if bad else ("mid" if mid else ("low" if low else "ok"))
        out[c] = {"sev": sev, "issues": bad + mid + low, "file": fns[c], "img": url or "", "type": g["type"]}
    json.dump(out, open(os.path.join(OUT, "landmark_master_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("landmark", Counter(v["sev"] for v in out.values()))


# ----------------------------------------------------------------------- other
def audit_other():
    out = {}
    # English: answer in choices, image reachable
    E = json.load(open(os.path.join(DATA, "English_MasterData.json"), encoding="utf-8"))
    ev = [e for e in E if (e.get("image_url") or "").startswith("http")]
    http = run_http(list({e["image_url"] for e in ev}))
    issues = []
    for e in E:
        ch = [c.strip() for c in str(e.get("choices", "")).split("|")]
        if e["correct_answer"].strip() not in ch:
            issues.append(("English", e["question_id"], "เฉลยไม่อยู่ในตัวเลือก"))
        if len(set(ch)) != len(ch):
            issues.append(("English", e["question_id"], "ตัวเลือกซ้ำกัน"))
        if (e.get("image_url") or "").startswith("http"):
            st = http[e["image_url"]]
            if not st or st[0] not in (200, 206):
                issues.append(("English", e["question_id"], "รูปเปิดไม่ได้ HTTP %s" % (st[0] if st else "?")))
    # Transit
    T = json.load(open(os.path.join(DATA, "Transit_MasterData.json"), encoding="utf-8"))
    ids = Counter(t["station_id"] for t in T)
    for t in T:
        if ids[t["station_id"]] > 1:
            issues.append(("Transit", t["station_id"], "รหัสสถานีซ้ำ"))
    tu = []
    for t in T:
        for k in ("landmark_image",):
            pass
    # Geography provinces/countries: coordinates present
    G = json.load(open(os.path.join(DATA, "Geography_MasterData.json"), encoding="utf-8"))
    for g in G:
        if g["type"] in ("province", "country") and (not g.get("latitude") or not g.get("longitude")):
            issues.append(("Geography", g["code"], "ไม่มีพิกัด"))
        if g["type"] == "country" and not g.get("name_th"):
            issues.append(("Geography", g["code"], "ไม่มีชื่อไทย"))
    # WordGame / Phonetic
    W = json.load(open(os.path.join(DATA, "WordGame_MasterData.json"), encoding="utf-8"))
    wc = Counter(w["word"].lower() for w in W)
    for w in W:
        if wc[w["word"].lower()] > 1:
            issues.append(("WordGame", w["word"], "คำซ้ำ"))
        if int(w["length"]) != len(w["word"]):
            issues.append(("WordGame", w["word"], "length ไม่ตรงกับความยาวคำ"))
    PH = json.load(open(os.path.join(DATA, "Phonetic_Decoder_MasterData.json"), encoding="utf-8"))
    for p in PH:
        if int(p["letter_count"]) != len(re.sub(r"[^A-Za-z]", "", p["romanized_answer"])):
            issues.append(("Phonetic", p["id"], "letter_count ไม่ตรงกับคำตอบ (%s)" % p["romanized_answer"]))
    json.dump([{"cat": a, "id": b, "issue": c} for a, b, c in issues], open(os.path.join(OUT, "other_master_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("other issues", len(issues), Counter((a, c.split(" HTTP")[0]) for a, b, c in issues).most_common(12))


if __name__ == "__main__":
    for fn in (audit_picture, audit_logo, audit_landmark, audit_other):
        fn()
