#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Find the Thai nickname (ชื่อเล่น) of each 'Thai Celebs & Artists' picture, from sources only (never guessed).

  python tools/review/nick_celebs.py
-> data/expansion/celeb_nicknames.json  {image_id: {nick, confidence, evidence[], th_name, en_name, candidates[]}}

Evidence sources:
  W  Wikidata P1449 (nickname) value(s)
  T  th.wikipedia lead text: 'ชื่อเล่น X' / 'ชื่อเล่นว่า X' / 'มีชื่อเล่นว่า X'
  A  Wikidata Thai alias that is short (<= 8 chars) and not the real name
confidence: high   = nickname found in >= 2 sources
            medium = found in 1 source (W or T)
            low    = only a short Thai alias (A) -> must be confirmed by the human reviewer
"""
import difflib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")
UA = {"User-Agent": "LenLearnTriviaDataBuilder/1.0 (educational trivia game)"}
THAI = re.compile(r"^[฀-๿]+$")


def get(url):
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (a + 1))
    return {}


def main():
    allrows = json.load(open(os.path.join(EXP, "picture_candidates.json"), encoding="utf-8"))
    ent = {}
    ids = [r["wikidata_qid"] for r in allrows]
    for i in range(0, len(ids), 50):
        ent.update(get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]), "props": "claims|aliases|labels|sitelinks", "languages": "th|en", "format": "json"})).get("entities", {}))
    # Thai people: the Thai-celeb category, or any person whose citizenship (P27) is Thailand (Q869) - e.g. Lisa in K-Pop & T-Pop
    def is_thai_person(r):
        e = ent.get(r["wikidata_qid"], {})
        human = any(c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") == "Q5" for c in e.get("claims", {}).get("P31", []))
        thai = any(c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") == "Q869" for c in e.get("claims", {}).get("P27", []))
        return r["category"] == "Thai Celebs & Artists" or (human and thai)
    rows = [r for r in allrows if is_thai_person(r)]
    out = {}
    for r in rows:
        e = ent.get(r["wikidata_qid"], {})
        th_label = (e.get("labels", {}).get("th") or {}).get("value", "")
        en_label = (e.get("labels", {}).get("en") or {}).get("value", "")
        cands = {}

        def add(n, src):
            n = re.sub(r"\s+", " ", n).strip(" .,;:()\"'")
            if n and 1 <= len(n) <= 12:
                cands.setdefault(n, set()).add(src)

        for c in e.get("claims", {}).get("P1449", []):
            v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
            if isinstance(v, dict) and v.get("language") in ("th", "en"):
                add(v["text"], "W")
        title = (e.get("sitelinks", {}).get("thwiki") or {}).get("title")
        lead = ""
        if title:
            d = get("https://th.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "titles": title, "format": "json", "redirects": 1}))
            lead = " ".join(p.get("extract", "") for p in d.get("query", {}).get("pages", {}).values())
            for m in re.finditer(r"(?:ชื่อเล่น(?:ว่า)?|มีชื่อเล่นว่า)\s*[:：]?\s*([^\s,;()（）/]+(?: [^\s,;()（）/]+)?)", lead):
                w = m.group(1).split(" ")[0] if re.match(r"^[฀-๿]+ (?:ชื่อ|เกิด|เป็น|หรือ)", m.group(1)) else m.group(1)
                add(w, "T")
        real = set((th_label + " " + r["answer_name"]).replace("(", " ").replace(")", " ").split())
        for al in e.get("aliases", {}).get("th", []):
            v = al["value"]
            first = v.split(" ")[0]
            if THAI.match(first) and len(first) <= 8 and first not in real and not re.search(r"นักแสดง|นักร้อง|นาง|พิธีกร|ผู้", v):
                add(first, "A")
        # a "nickname" that is only a spelling variant of the real first name is not a nickname
        for k in list(cands):
            if any(k != t and k not in t and difflib.SequenceMatcher(None, k, t).ratio() >= 0.8 for t in real if len(t) > 2):
                del cands[k]
        best = sorted(cands.items(), key=lambda kv: (not (kv[1] & {"W", "T"}), -len(kv[1]), kv[0]))
        nick, conf = "", "none"
        if best:
            nick = best[0][0]
            n = len(best[0][1])
            conf = "high" if n >= 2 and best[0][1] & {"W", "T"} else ("medium" if best[0][1] & {"W", "T"} else "low")
            if len([c for c in best if c[1] & {"W", "T"} and THAI.match(c[0])]) > 1:
                conf = "conflict"  # two different nicknames backed by W/T: human must choose
        out[r["image_id"]] = {"nick": nick, "confidence": conf, "th_name": th_label, "en_name": en_label,
                              "candidates": {k: sorted(v) for k, v in best}, "th_wiki": title or "",
                              "lead_snippet": lead[:160]}
        time.sleep(0.2)
    json.dump(out, open(os.path.join(EXP, "celeb_nicknames.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(k, v["confidence"], repr(v["nick"]), v["candidates"], "|", v["th_name"])


# editorial overrides where the public calls the person by stage name, not the legal nickname
NICK_OVERRIDE = {
    "pic_celeb_056": "บัวขาว",  # Buakaw: ring name is what everyone says (legal nickname บัติ stays as alias)
    "pic_kpop_031": "ลิซ่า",   # Lisa (BLACKPINK): stage name ลิซ่า (Wikidata Thai alias); childhood nickname ป๊อกแป๊ก kept as alias
    "pic_celeb_035": "แอน",     # Ann Thongprasom: known as แอน (th-wiki also lists บุ๋ม -> kept as alias)
}


def apply():
    """answer_name = 'nickname real name (English)'; aliases get nickname, nickname+first name, stage name"""
    cp = os.path.join(EXP, "picture_candidates.json")
    rows = json.load(open(cp, encoding="utf-8"))
    nk = json.load(open(os.path.join(EXP, "celeb_nicknames.json"), encoding="utf-8"))
    # always rebuild from the ORIGINAL aliases so re-running is idempotent
    orig = {}
    bp = os.path.join(EXP, "picture_candidates.before_review.json")
    if os.path.exists(bp):
        orig = {x["image_id"]: x["accept_aliases"] for x in json.load(open(bp, encoding="utf-8"))}
    n = 0
    for r in rows:
        v = nk.get(r["image_id"])
        if not v or not v["nick"]:
            continue
        if not r.get("answer_name_before_nick"):
            r["answer_name_before_nick"] = r["answer_name"]
        base = r["answer_name_before_nick"]
        m = re.match(r"^(.*?)\s*\((.*)\)\s*$", base)
        th_full, en = (m.group(1), m.group(2)) if m else (base, "")
        nick = NICK_OVERRIDE.get(r["image_id"], v["nick"])
        r["nickname"] = nick
        r["nickname_confidence"] = v["confidence"]
        shown = th_full if th_full.startswith(nick) else f"{nick} {th_full}"
        r["answer_name"] = f"{shown} ({en})" if en else shown
        first = th_full.split(" ")[0]
        al = [a.strip() for a in (orig.get(r["image_id"], r.get("accept_aliases")) or "").split(",") if a.strip()]
        al = [a for a in al if a not in ("ร้อยโท",)]
        sourced = [c for c, s in v["candidates"].items() if (set(s) & {"W", "T"} or r["image_id"] in NICK_OVERRIDE) and THAI.match(c)]
        extra = [nick] + ([f"{nick} {first}"] if first != nick else []) + [th_full, first] + [c for c in sourced if c != nick]
        seen, out = set(), []
        for a in extra + al:
            if a.lower() not in seen:
                seen.add(a.lower()); out.append(a)
        r["accept_aliases"] = ", ".join(out)
        n += 1
    json.dump(rows, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("nicknames applied to", n, "celebs")


if __name__ == "__main__":
    apply() if "--apply" in sys.argv else main()
