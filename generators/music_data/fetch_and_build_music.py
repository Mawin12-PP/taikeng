# -*- coding: utf-8 -*-
"""
Robust iTunes Batch Fetcher & Music Master Data Builder
"""

import json
import logging
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

CACHE_PATH = os.path.join(REPO_ROOT, "tools", "itunes_search_cache.json")


def load_cache() -> Dict[str, Any]:
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_cache(cache: Dict[str, Any]):
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def fetch_itunes_query(term: str, country: str = "TH", limit: int = 50, cache: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    cache_key = f"{country}:{limit}:{term.strip().lower()}"
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    params = {"term": term, "entity": "song", "limit": limit, "country": country}
    url = f"https://itunes.apple.com/search?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})

    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                results = data.get("results", [])
                if cache is not None:
                    cache[cache_key] = results
                    save_cache(cache)
                logger.info(f"Fetched '{term}' ({country}): {len(results)} items")
                return results
        except urllib.error.HTTPError as e:
            if e.code == 429:
                logger.warning(f"Rate limited (429) for '{term}'. Sleeping 10s...")
                time.sleep(10)
            else:
                logger.warning(f"HTTPError {e.code} for '{term}': {e.reason}")
                time.sleep(3)
        except Exception as e:
            logger.warning(f"Error querying '{term}': {e}")
            time.sleep(3)

    if cache is not None:
        cache[cache_key] = []
        save_cache(cache)
    return []


def clean_norm(s: str) -> str:
    s = re.sub(r"[\(\[].*?[\)\]]", "", s)
    s = re.sub(r"[^\w\s]", "", s)
    return s.lower().strip()


def find_best_match(target_title: str, results: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    target_clean = clean_norm(target_title)
    if not target_clean:
        return None

    # 1. Exact match on trackName
    for r in results:
        r_name = clean_norm(r.get("trackName", ""))
        if r_name == target_clean:
            return r

    # 2. Substring match
    for r in results:
        r_name = clean_norm(r.get("trackName", ""))
        if target_clean in r_name or r_name in target_clean:
            # Check length ratio to avoid short substrings matching long names
            if len(r_name) > 0 and len(target_clean) / max(len(r_name), len(target_clean)) > 0.4:
                return r

    return None



def get_specs():
    specs = []
    def add(art, tit, search, genre, art_type, gender, lang, fame, era):
        specs.append({
            "artist": art,
            "title": tit,
            "search": search,
            "genre": genre,
            "artist_type": art_type,
            "vocal_gender": gender,
            "language": lang,
            "fame_tier": fame,
            "era_tag": era
        })

    # เบิร์ด ธงไชย
    add("เบิร์ด ธงไชย", "คู่กัด", "เบิร์ด ธงไชย คู่กัด", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "พริกขี้หนู", "เบิร์ด ธงไชย พริกขี้หนู", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "บูมเมอแรง", "เบิร์ด ธงไชย บูมเมอแรง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "สบาย สบาย", "เบิร์ด ธงไชย สบาย สบาย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "หมอกหรือควัน", "เบิร์ด ธงไชย หมอกหรือควัน", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "ก็เลิกกันแล้ว", "เบิร์ด ธงไชย ก็เลิกกันแล้ว", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("เบิร์ด ธงไชย", "เล่าสู่กันฟัง", "เบิร์ด ธงไชย เล่าสู่กันฟัง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")

    # Getsunova
    add("Getsunova", "ไกลแค่ไหน คือ ใกล้", "Getsunova ไกลแค่ไหน คือ ใกล้", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Getsunova", "คำถามซึ่งไร้คนตอบ", "Getsunova คำถามซึ่งไร้คนตอบ", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Getsunova", "อยู่ตรงนี้ นานกว่านี้", "Getsunova อยู่ตรงนี้ นานกว่านี้", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Getsunova", "คนไม่จำเป็น", "Getsunova คนไม่จำเป็น", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Getsunova", "แตกต่างเหมือนกัน", "Getsunova แตกต่างเหมือนกัน", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Getsunova", "พระเอกจำลอง", "Getsunova พระเอกจำลอง", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Getsunova", "รู้ดีว่าไม่พร้อม", "Getsunova รู้ดีว่าไม่พร้อม", "indy", "band", "male-vocal", "lang-th", "popular", "2010s")

    # ป๊อบ ปองกูล
    add("ป๊อบ ปองกูล", "ปล่อย", "ป๊อบ ปองกูล ปล่อย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ป๊อบ ปองกูล", "ได้ ไม่ได้", "ป๊อบ ปองกูล ได้ ไม่ได้", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2010s")
    add("ป๊อบ ปองกูล", "สลักจิต", "ป๊อบ ปองกูล สลักจิต", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("ป๊อบ ปองกูล", "ระยะปลอดภัย", "ป๊อบ ปองกูล ระยะปลอดภัย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("ป๊อบ ปองกูล", "ยิ่งไม่รู้ ยิ่งต้องทำ", "ป๊อบ ปองกูล ยิ่งไม่รู้ ยิ่งต้องทำ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ป๊อบ ปองกูล", "แพ้คำว่ารัก", "ป๊อบ ปองกูล แพ้คำว่ารัก", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ป๊อบ ปองกูล", "ภาพจำ", "ป๊อบ ปองกูล ภาพจำ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")

    # บอย Peacemaker
    add("บอย Peacemaker", "ส่วนเกิน", "Peacemaker ส่วนเกิน", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("บอย Peacemaker", "พื้นที่ทับซ้อน", "Boy Peacemaker พื้นที่ทับซ้อน", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("บอย Peacemaker", "ความอ่อนแอ", "Boy Peacemaker ความอ่อนแอ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("บอย Peacemaker", "การเปลี่ยนแปลง", "Boy Peacemaker การเปลี่ยนแปลง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("บอย Peacemaker", "ระยะสุดท้าย", "Boy Peacemaker ระยะสุดท้าย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("บอย Peacemaker", "เฉียด", "Boy Peacemaker เฉียด", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2010s")
    add("บอย Peacemaker", "เรื่องบนเตียง", "Peacemaker เรื่องบนเตียง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")

    # ดา เอ็นโดรฟิน
    add("ดา เอ็นโดรฟิน", "ได้ยินไหม", "ดา เอ็นโดรฟิน ได้ยินไหม", "thai-rock", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "น้ำเต็มแก้ว", "Endorphine น้ำเต็มแก้ว", "thai-rock", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "เพื่อนสนิท", "Endorphine เพื่อนสนิท", "thai-rock", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "สิ่งสำคัญ", "Endorphine สิ่งสำคัญ", "thai-rock", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "คืนข้ามปี", "ดา เอ็นโดรฟิน คืนข้ามปี", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "คำขอสุดท้าย", "ดา เอ็นโดรฟิน คำขอสุดท้าย", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("ดา เอ็นโดรฟิน", "อย่าทำให้ฟ้าผิดหวัง", "ดา เอ็นโดรฟิน อย่าทำให้ฟ้าผิดหวัง", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")

    # นิว จิ๋ว
    add("นิว จิ๋ว", "ไม่รักไม่ต้อง", "นิว จิ๋ว ไม่รักไม่ต้อง", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("นิว จิ๋ว", "คนเจ้าน้ำตา", "นิว จิ๋ว คนเจ้าน้ำตา", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("นิว จิ๋ว", "รอแล้วได้อะไร", "นิว จิ๋ว รอแล้วได้อะไร", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("นิว จิ๋ว", "ถ้าไม่ฟังจะถามทำไม", "นิว จิ๋ว ถ้าไม่ฟังจะถามทำไม", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("นิว จิ๋ว", "ฉันก็รักของฉัน", "นิว จิ๋ว ฉันก็รักของฉัน", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("นิว จิ๋ว", "เล่นของสูง", "นิว จิ๋ว เล่นของสูง", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("นิว จิ๋ว", "หยุดบอกเลิกกันเสียที", "นิว จิ๋ว หยุดบอกเลิกกันเสียที", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "2010s")

    # อ๊อฟ ปองศักดิ์
    add("อ๊อฟ ปองศักดิ์", "แทงข้างหลัง..ทะลุถึงหัวใจ", "อ๊อฟ ปองศักดิ์ แทงข้างหลัง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("อ๊อฟ ปองศักดิ์", "ผู้ชายคนนี้กำลังหมดแรง", "อ๊อฟ ปองศักดิ์ ผู้ชายคนนี้กำลังหมดแรง", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("อ๊อฟ ปองศักดิ์", "จุดอ่อนของฉันอยู่ที่หัวใจ", "อ๊อฟ ปองศักดิ์ จุดอ่อนของฉันอยู่ที่หัวใจ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("อ๊อฟ ปองศักดิ์", "จากคนรักเก่า", "อ๊อฟ ปองศักดิ์ จากคนรักเก่า", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("อ๊อฟ ปองศักดิ์", "คำถามที่ต้องตอบ", "อ๊อฟ ปองศักดิ์ คำถามที่ต้องตอบ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("อ๊อฟ ปองศักดิ์", "เรื่องจริงยิ่งกว่านิยาย", "อ๊อฟ ปองศักดิ์ เรื่องจริงยิ่งกว่านิยาย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("อ๊อฟ ปองศักดิ์", "เจ็บแต่จบ", "อ๊อฟ ปองศักดิ์ เจ็บแต่จบ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")

    # YUNGTARR (15 tracks)
    add("YUNGTARR", "ครองโลก", "YUNGTARR ครองโลก", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YUNGTARR", "คำนึง", "YUNGTARR คำนึง", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YUNGTARR", "ชัดเจนในเลนเรา", "YUNGTARR ชัดเจนในเลนเรา", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YUNGTARR", "มั่นใจหน่อยดิว่ะ", "YUNGTARR มั่นใจหน่อยดิว่ะ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YUNGTARR", "วิคตอเรีย", "YUNGTARR วิคตอเรีย", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "เข้าใจในส่วนผสม", "YUNGTARR เข้าใจในส่วนผสม", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "จุมพิต", "YUNGTARR จุมพิต", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "กรุณา", "YUNGTARR กรุณา", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "คุณนายจักรวาล", "YUNGTARR คุณนายจักรวาล", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "อำเภอใจ", "YUNGTARR อำเภอใจ", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "แก้วโฟมมหาสเน่ห์", "YUNGTARR แก้วโฟมมหาสเน่ห์", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "มีร่มให้ยืม", "YUNGTARR มีร่มให้ยืม", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "นิราศ", "YUNGTARR นิราศ", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "LEFT 4 ซึ้ง", "YUNGTARR LEFT 4 ซึ้ง", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("YUNGTARR", "สวัสดีค้าบ", "YUNGTARR สวัสดีค้าบ", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")

    # URBOYTJ
    add("URBOYTJ", "วายร้าย (Villain)", "URBOYTJ วายร้าย", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("URBOYTJ", "เค้าก่อน", "URBOYTJ เค้าก่อน", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("URBOYTJ", "รังเกียจกันไหม", "URBOYTJ รังเกียจกันไหม", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("URBOYTJ", "ถามคำ", "URBOYTJ ถามคำ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("URBOYTJ", "ซุปเปอร์ไซย่า", "URBOYTJ ซุปเปอร์ไซย่า", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("URBOYTJ", "ชูมือขึ้น", "URBOYTJ ชูมือขึ้น", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2010s")
    add("URBOYTJ", "ไม่ตอบเลยนะ", "URBOYTJ ไม่ตอบเลยนะ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")

    # YOUNGOHM
    add("YOUNGOHM", "ธาตุทองซาวด์", "YOUNGOHM ธาตุทองซาวด์", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YOUNGOHM", "เฉยเมย", "YOUNGOHM เฉยเมย", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("YOUNGOHM", "ธารารัตน์", "YOUNGOHM ธารารัตน์", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("YOUNGOHM", "ดูไว้", "YOUNGOHM ดูไว้", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("YOUNGOHM", "ก่อนนอนคืนนี้", "YOUNGOHM ก่อนนอนคืนนี้", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YOUNGOHM", "ไฟเย็น", "YOUNGOHM ไฟเย็น", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YOUNGOHM", "คอแห้ง", "F.HERO x YOUNGOHM คอแห้ง", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")

    # ILLSLICK
    add("ILLSLICK", "ถ้าเธอต้องเลือก", "ILLSLICK ถ้าเธอต้องเลือก", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ILLSLICK", "จูบ", "ILLSLICK จูบ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ILLSLICK", "ใจร้าย", "ILLSLICK ใจร้าย", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ILLSLICK", "กลัวเครื่องบิน", "ILLSLICK กลัวเครื่องบิน", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("ILLSLICK", "รักเมียที่สุดในโลก", "ILLSLICK รักเมียที่สุดในโลก", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ILLSLICK", "Set Zero", "ILLSLICK Set Zero", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2010s")
    add("ILLSLICK", "คำถามโง่ๆ", "ILLSLICK คำถามโง่ๆ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")

    # MILLI
    add("MILLI", "พักก่อน", "MILLI พักก่อน", "hip-hop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("MILLI", "สุดปัง", "MILLI สุดปัง", "hip-hop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("MILLI", "17 นาที", "MILLI 17 นาที", "hip-hop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("MILLI", "สาธุ", "MILLI สาธุ", "hip-hop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("MILLI", "Sad Aerobic", "MILLI Sad Aerobic", "hip-hop", "solo", "female-vocal", "lang-th", "popular", "2020s")
    add("MILLI", "Not Yet", "MILLI Not Yet", "hip-hop", "solo", "female-vocal", "lang-th", "popular", "2020s")
    add("MILLI", "Welcome", "MILLI Welcome", "hip-hop", "solo", "female-vocal", "lang-th", "popular", "2020s")

    # F.HERO
    add("F.HERO", "เสือสิ้นลาย", "F.HERO เสือสิ้นลาย", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("F.HERO", "จำเก่ง", "F.HERO จำเก่ง", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("F.HERO", "มีแค่เรา", "F.HERO มีแค่เรา", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("F.HERO", "ชูใจ", "F.HERO ชูใจ", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("F.HERO", "Money Honey", "F.HERO Money Honey", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("F.HERO", "คอแห้ง", "F.HERO x Ja คอแห้ง", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("F.HERO", "ราตรีสวัสดิ์", "F.HERO ราตรีสวัสดิ์", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")

    # Joey Boy
    add("Joey Boy", "กะหล่ำปลี", "Joey Boy กะหล่ำปลี", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("Joey Boy", "ลอยทะเล", "Joey Boy ลอยทะเล", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("Joey Boy", "สาละวัน", "Joey Boy สาละวัน", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("Joey Boy", "อภินิหาร", "Joey Boy อภินิหาร", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("Joey Boy", "ร้ายก็รัก", "Joey Boy ร้ายก็รัก", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("Joey Boy", "สมาคมตาชั้นเดียว", "Joey Boy สมาคมตาชั้นเดียว", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "90s")
    add("Joey Boy", "เมียไม่มี", "Joey Boy เมียไม่มี", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")

    # SARAN
    add("SARAN", "ลืมแทบไม่ไหว", "SARAN ลืมแทบไม่ไหว", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("SARAN", "ใจพัง", "SARAN ใจพัง", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("SARAN", "ลืมไป", "SARAN ลืมไป", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("SARAN", "สิ้นสุดทางเพื่อน", "SARAN สิ้นสุดทางเพื่อน", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("SARAN", "พักก่อนเถอะ", "SARAN พักก่อนเถอะ", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("SARAN", "ร้องไห้แข่งกับฝน", "SARAN ร้องไห้แข่งกับฝน", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("SARAN", "ปล่อยไปตามทาง", "SARAN ปล่อยไปตามทาง", "hip-hop", "solo", "male-vocal", "lang-th", "popular", "2020s")

    # PiXXiE
    add("PiXXiE", "มูเตลู (MUTELU)", "PiXXiE มูเตลู", "t-pop", "group", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("PiXXiE", "เกินต้าน (Too Cute)", "PiXXiE เกินต้าน", "t-pop", "group", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("PiXXiE", "เด็ด (DED)", "PiXXiE เด็ด", "t-pop", "group", "female-vocal", "lang-th", "popular", "2020s")
    add("PiXXiE", "NOT BAD", "PiXXiE NOT BAD", "t-pop", "group", "female-vocal", "lang-th", "popular", "2020s")
    add("PiXXiE", "ชอบอยู่คนเดียว", "PiXXiE ชอบอยู่คนเดียว", "t-pop", "group", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("PiXXiE", "FEAT", "PiXXiE FEAT", "t-pop", "group", "female-vocal", "lang-th", "popular", "2020s")
    add("PiXXiE", "ติดฝน (rain)", "PiXXiE ติดฝน", "t-pop", "group", "female-vocal", "lang-th", "mega-hit", "2020s")

    # PROXIE
    add("PROXIE", "คนไม่คุย (Silent Mode)", "PROXIE คนไม่คุย", "t-pop", "group", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("PROXIE", "Crazy Love (รักบ้าบอ)", "PROXIE Crazy Love", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")
    add("PROXIE", "ไม่สบายใจ (Hurts)", "PROXIE ไม่สบายใจ", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")
    add("PROXIE", "ตลับเกม (Tape)", "PROXIE ตลับเกม", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")
    add("PROXIE", "เจ็บอยู่ (Hurting)", "PROXIE เจ็บอยู่", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")
    add("PROXIE", "สถานะเบลอ (Blurry Status)", "PROXIE สถานะเบลอ", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")
    add("PROXIE", "ชอบเธออะ (Puppy Love)", "PROXIE ชอบเธออะ", "t-pop", "group", "male-vocal", "lang-th", "popular", "2020s")

    # Billkin
    add("Billkin", "กีดกัน (Skyline)", "Billkin กีดกัน", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Billkin", "แปลไม่ออก", "Billkin แปลไม่ออก", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Billkin", "โคตรพิเศษ", "Billkin โคตรพิเศษ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Billkin", "ชอบตัวเองตอนอยู่กับเธอ", "Billkin ชอบตัวเองตอนอยู่กับเธอ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Billkin", "MR.EVERYTHING", "Billkin MR.EVERYTHING", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Billkin", "การเดินทางที่สวยงาม", "Billkin การเดินทางที่สวยงาม", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("Billkin", "ยิ้มก็พอ", "Billkin ยิ้มก็พอ", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")

    # Jeff Satur
    add("Jeff Satur", "ลืมไปแล้วว่าลืมยังไง (Fade)", "Jeff Satur Fade", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Jeff Satur", "แค่เธอ (Why Don't You Stay)", "Jeff Satur แค่เธอ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Jeff Satur", "ซ่อน(ไม่)หา (Ghost)", "Jeff Satur ซ่อน(ไม่)หา", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Jeff Satur", "Dum Dum", "Jeff Satur Dum Dum", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("Jeff Satur", "วันนี้คือพรุ่งนี้ของเมื่อวาน (Loop)", "Jeff Satur Loop", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("Jeff Satur", "ส่วนน้อย (Yellow Leaf)", "Jeff Satur ส่วนน้อย", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")
    add("Jeff Satur", "ก่อนที่เธอจะลืมฝัน", "Jeff Satur ก่อนที่เธอจะลืมฝัน", "t-pop", "solo", "male-vocal", "lang-th", "popular", "2020s")

    # Freehand
    add("Freehand", "ก่อนพรุ่งนี้", "Freehand ก่อนพรุ่งนี้", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Freehand", "คลั่งรัก", "Freehand คลั่งรัก", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Freehand", "ขอให้เธอใจดี", "Freehand ขอให้เธอใจดี", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Freehand", "ดวงอาทิตย์ตก", "Freehand ดวงอาทิตย์ตก", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Freehand", "คืนนี้", "Freehand คืนนี้", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Freehand", "กลับมาเถอะ", "Freehand กลับมาเถอะ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Freehand", "จากความรู้สึก", "Freehand จากความรู้สึก", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")

    # YEW
    add("YEW", "ลมแล้ง", "YEW ลมแล้ง", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YEW", "ปล่อยให้เวลา", "YEW ปล่อยให้เวลา", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("YEW", "หมึกซึม", "YEW หมึกซึม", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("YEW", "ถ้าหากว่าเธอ", "YEW ถ้าหากว่าเธอ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("YEW", "วันนี้คงต้องพอ", "YEW วันนี้คงต้องพอ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("YEW", "ดอกไม้ไฟ", "YEW ดอกไม้ไฟ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("YEW", "โลกใบนี้", "YEW โลกใบนี้", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")

    # Phum Viphurit
    add("Phum Viphurit", "Lover Boy", "Phum Viphurit Lover Boy", "indy", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Phum Viphurit", "Long Gone", "Phum Viphurit Long Gone", "indy", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Phum Viphurit", "Hello, Anxiety", "Phum Viphurit Hello, Anxiety", "indy", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Phum Viphurit", "Wings", "Phum Viphurit Wings", "indy", "solo", "male-vocal", "lang-en", "popular", "2020s")
    add("Phum Viphurit", "Welcome Home", "Phum Viphurit Welcome Home", "indy", "solo", "male-vocal", "lang-en", "popular", "2020s")
    add("Phum Viphurit", "Strangers In A Dream", "Phum Viphurit Strangers In A Dream", "indy", "solo", "male-vocal", "lang-en", "popular", "2010s")
    add("Phum Viphurit", "The Art of Detaching One's Heart", "Phum Viphurit The Art of Detaching", "indy", "solo", "male-vocal", "lang-en", "popular", "2020s")

    # Zweed n' Roll
    add("Zweed n' Roll", "ช่วงเวลา", "Zweed n' Roll ช่วงเวลา", "indy", "band", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("Zweed n' Roll", "ไม่มีอะไรเหมือนเดิม", "Zweed n' Roll ไม่มีอะไรเหมือนเดิม", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")
    add("Zweed n' Roll", "อยู่คนเดียว", "Zweed n' Roll อยู่คนเดียว", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")
    add("Zweed n' Roll", "รอยยิ้ม", "Zweed n' Roll รอยยิ้ม", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")
    add("Zweed n' Roll", "Diary", "Zweed n' Roll Diary", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")
    add("Zweed n' Roll", "Wish", "Zweed n' Roll Wish", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")
    add("Zweed n' Roll", "คลิก", "Zweed n' Roll คลิก", "indy", "band", "female-vocal", "lang-th", "popular", "2020s")

    # Only Monday
    add("Only Monday", "ได้แต่นึกถึง", "Only Monday ได้แต่นึกถึง", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("Only Monday", "บรรเจิด", "Only Monday บรรเจิด", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Only Monday", "ทุกความทรงจำ", "Only Monday ทุกความทรงจำ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Only Monday", "สองมาตรฐาน", "Only Monday สองมาตรฐาน", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Only Monday", "ไม่เป็นไรหรอกมั้ง", "Only Monday ไม่เป็นไรหรอกมั้ง", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Only Monday", "ทิ้งไป", "Only Monday ทิ้งไป", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")
    add("Only Monday", "จดจำ", "Only Monday จดจำ", "indy", "band", "male-vocal", "lang-th", "popular", "2020s")

    # The Parkinson
    add("The Parkinson", "เพื่อนรัก", "The Parkinson เพื่อนรัก", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("The Parkinson", "จะบอกเธอว่ารัก", "The Parkinson จะบอกเธอว่ารัก", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("The Parkinson", "หมดแก้ว", "The Parkinson หมดแก้ว", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("The Parkinson", "แค่นี้...พอ", "The Parkinson แค่นี้...พอ", "indy", "band", "male-vocal", "lang-th", "popular", "2010s")
    add("The Parkinson", "ยินดีต้อนรับ", "The Parkinson ยินดีต้อนรับ", "indy", "band", "male-vocal", "lang-th", "popular", "2010s")
    add("The Parkinson", "เสมอ", "The Parkinson เสมอ", "indy", "band", "male-vocal", "lang-th", "popular", "2010s")
    add("The Parkinson", "คนชั่ว 2018", "The Parkinson คนชั่ว 2018", "indy", "band", "male-vocal", "lang-th", "popular", "2010s")

    # BLACKPINK (15 tracks)
    add("BLACKPINK", "DDU-DU DDU-DU", "BLACKPINK DDU-DU DDU-DU", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "Kill This Love", "BLACKPINK Kill This Love", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "How You Like That", "BLACKPINK How You Like That", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BLACKPINK", "Pink Venom", "BLACKPINK Pink Venom", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BLACKPINK", "Shut Down", "BLACKPINK Shut Down", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BLACKPINK", "As If It's Your Last", "BLACKPINK As If It's Your Last", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "BOOMBAYAH", "BLACKPINK BOOMBAYAH", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "Whistle", "BLACKPINK Whistle", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "Playing With Fire", "BLACKPINK Playing With Fire", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("BLACKPINK", "Lovesick Girls", "BLACKPINK Lovesick Girls", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BLACKPINK", "Ice Cream", "BLACKPINK Ice Cream", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BLACKPINK", "Typa Girl", "BLACKPINK Typa Girl", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("BLACKPINK", "Tally", "BLACKPINK Tally", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("BLACKPINK", "Pretty Savage", "BLACKPINK Pretty Savage", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("BLACKPINK", "Forever Young", "BLACKPINK Forever Young", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")

    # aespa (15 tracks)
    add("aespa", "Black Mamba", "aespa Black Mamba", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Next Level", "aespa Next Level", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Savage", "aespa Savage", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Dreams Come True", "aespa Dreams Come True", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Girls", "aespa Girls", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Illusion", "aespa Illusion", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("aespa", "Spicy", "aespa Spicy", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Drama", "aespa Drama", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Supernova", "aespa Supernova", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Armageddon", "aespa Armageddon", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("aespa", "Live My Life", "aespa Live My Life", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("aespa", "Hold On Tight", "aespa Hold On Tight", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("aespa", "Thirsty", "aespa Thirsty", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("aespa", "Salty & Sweet", "aespa Salty & Sweet", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("aespa", "Welcome To MY World", "aespa Welcome To MY World", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")

    # (G)I-DLE (4 tracks)
    add("(G)I-DLE", "TOMBOY", "(G)I-DLE TOMBOY", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("(G)I-DLE", "Nxde", "(G)I-DLE Nxde", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("(G)I-DLE", "Queencard", "(G)I-DLE Queencard", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("(G)I-DLE", "Fate", "(G)I-DLE Fate", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # LE SSERAFIM (4 tracks)
    add("LE SSERAFIM", "ANTIFRAGILE", "LE SSERAFIM ANTIFRAGILE", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("LE SSERAFIM", "UNFORGIVEN", "LE SSERAFIM UNFORGIVEN", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("LE SSERAFIM", "Perfect Night", "LE SSERAFIM Perfect Night", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("LE SSERAFIM", "EASY", "LE SSERAFIM EASY", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # BTS (4 tracks)
    add("BTS", "Dynamite", "BTS Dynamite", "k-pop", "group", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("BTS", "Butter", "BTS Butter", "k-pop", "group", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("BTS", "Boy With Luv", "BTS Boy With Luv", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")
    add("BTS", "Spring Day", "BTS Spring Day", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")

    # NewJeans (4 tracks)
    add("NewJeans", "Hype Boy", "NewJeans Hype Boy", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("NewJeans", "OMG", "NewJeans OMG", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("NewJeans", "Ditto", "NewJeans Ditto", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("NewJeans", "Super Shy", "NewJeans Super Shy", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # TWICE (4 tracks)
    add("TWICE", "TT", "TWICE TT", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("TWICE", "Feel Special", "TWICE Feel Special", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("TWICE", "The Feels", "TWICE The Feels", "k-pop", "group", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("TWICE", "What is Love?", "TWICE What is Love", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")

    # IVE (4 tracks)
    add("IVE", "ELEVEN", "IVE ELEVEN", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("IVE", "LOVE DIVE", "IVE LOVE DIVE", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("IVE", "After LIKE", "IVE After LIKE", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("IVE", "I AM", "IVE I AM", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # SEVENTEEN (4 tracks)
    add("SEVENTEEN", "VERY NICE", "SEVENTEEN VERY NICE", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")
    add("SEVENTEEN", "HOT", "SEVENTEEN HOT", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2020s")
    add("SEVENTEEN", "Super", "SEVENTEEN Super", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2020s")
    add("SEVENTEEN", "MAESTRO", "SEVENTEEN MAESTRO", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2020s")

    # ITZY (4 tracks)
    add("ITZY", "DALLA DALLA", "ITZY DALLA DALLA", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("ITZY", "WANNABE", "ITZY WANNABE", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("ITZY", "Not Shy", "ITZY Not Shy", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("ITZY", "LOCO", "ITZY LOCO", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # Red Velvet (4 tracks)
    add("Red Velvet", "Psycho", "Red Velvet Psycho", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("Red Velvet", "Bad Boy", "Red Velvet Bad Boy", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("Red Velvet", "Red Flavor", "Red Velvet Red Flavor", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")
    add("Red Velvet", "Peek-A-Boo", "Red Velvet Peek-A-Boo", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2010s")

    # EXO (4 tracks)
    add("EXO", "Love Shot", "EXO Love Shot", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")
    add("EXO", "Monster", "EXO Monster", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")
    add("EXO", "Ko Ko Bop", "EXO Ko Ko Bop", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")
    add("EXO", "Growl", "EXO Growl", "k-pop", "group", "male-vocal", "lang-kr", "mega-hit", "2010s")

    # BABYMONSTER (4 tracks)
    add("BABYMONSTER", "BATTER UP", "BABYMONSTER BATTER UP", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BABYMONSTER", "SHEESH", "BABYMONSTER SHEESH", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")
    add("BABYMONSTER", "LIKE THAT", "BABYMONSTER LIKE THAT", "k-pop", "group", "female-vocal", "lang-kr", "popular", "2020s")
    add("BABYMONSTER", "FOREVER", "BABYMONSTER FOREVER", "k-pop", "group", "female-vocal", "lang-kr", "mega-hit", "2020s")

    # Taylor Swift (15 tracks)
    add("Taylor Swift", "Love Story", "Taylor Swift Love Story", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2000s")
    add("Taylor Swift", "You Belong With Me", "Taylor Swift You Belong With Me", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2000s")
    add("Taylor Swift", "Blank Space", "Taylor Swift Blank Space", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Shake It Off", "Taylor Swift Shake It Off", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Cruel Summer", "Taylor Swift Cruel Summer", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Anti-Hero", "Taylor Swift Anti-Hero", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Taylor Swift", "All Too Well", "Taylor Swift All Too Well", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Style", "Taylor Swift Style", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Wildest Dreams", "Taylor Swift Wildest Dreams", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "We Are Never Ever Getting Back Together", "Taylor Swift We Are Never Ever Getting Back Together", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "I Knew You Were Trouble", "Taylor Swift I Knew You Were Trouble", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Look What You Made Me Do", "Taylor Swift Look What You Made Me Do", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Lover", "Taylor Swift Lover", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Taylor Swift", "Karma", "Taylor Swift Karma", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Taylor Swift", "Fortnight", "Taylor Swift Fortnight", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")

    # Bruno Mars (3 tracks)
    add("Bruno Mars", "Just The Way You Are", "Bruno Mars Just The Way You Are", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Bruno Mars", "Leave The Door Open", "Bruno Mars Leave The Door Open", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("Bruno Mars", "Talking to the Moon", "Bruno Mars Talking to the Moon", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Ed Sheeran (4 tracks)
    add("Ed Sheeran", "Shape of You", "Ed Sheeran Shape of You", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Ed Sheeran", "Thinking Out Loud", "Ed Sheeran Thinking Out Loud", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Ed Sheeran", "Perfect", "Ed Sheeran Perfect", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Ed Sheeran", "Photograph", "Ed Sheeran Photograph", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Justin Bieber (3 tracks)
    add("Justin Bieber", "Baby", "Justin Bieber Baby", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Justin Bieber", "Sorry", "Justin Bieber Sorry", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Justin Bieber", "Love Yourself", "Justin Bieber Love Yourself", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Ariana Grande (4 tracks)
    add("Ariana Grande", "7 rings", "Ariana Grande 7 rings", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Ariana Grande", "thank u, next", "Ariana Grande thank u next", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Ariana Grande", "supernatural", "Ariana Grande supernatural", "global-pop", "solo", "female-vocal", "lang-en", "popular", "2020s")
    add("Ariana Grande", "we can't be friends", "Ariana Grande we can't be friends", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")

    # The Weeknd (4 tracks)
    add("The Weeknd", "Blinding Lights", "The Weeknd Blinding Lights", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("The Weeknd", "Starboy", "The Weeknd Starboy", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("The Weeknd", "Save Your Tears", "The Weeknd Save Your Tears", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("The Weeknd", "The Hills", "The Weeknd The Hills", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Billie Eilish (4 tracks)
    add("Billie Eilish", "bad guy", "Billie Eilish bad guy", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Billie Eilish", "ocean eyes", "Billie Eilish ocean eyes", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Billie Eilish", "everything i wanted", "Billie Eilish everything i wanted", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Billie Eilish", "BIRDS OF A FEATHER", "Billie Eilish BIRDS OF A FEATHER", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")

    # Dua Lipa (3 tracks)
    add("Dua Lipa", "Don't Start Now", "Dua Lipa Don't Start Now", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")
    add("Dua Lipa", "Levitating", "Dua Lipa Levitating", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Dua Lipa", "New Rules", "Dua Lipa New Rules", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2010s")

    # Charlie Puth (4 tracks)
    add("Charlie Puth", "Attention", "Charlie Puth Attention", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Charlie Puth", "We Don't Talk Anymore", "Charlie Puth We Don't Talk Anymore", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Charlie Puth", "See You Again", "Wiz Khalifa See You Again Charlie Puth", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Charlie Puth", "Light Switch", "Charlie Puth Light Switch", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2020s")

    # Olivia Rodrigo (4 tracks)
    add("Olivia Rodrigo", "drivers license", "Olivia Rodrigo drivers license", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Olivia Rodrigo", "good 4 u", "Olivia Rodrigo good 4 u", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Olivia Rodrigo", "vampire", "Olivia Rodrigo vampire", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")
    add("Olivia Rodrigo", "deja vu", "Olivia Rodrigo deja vu", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")

    # Maroon 5 (4 tracks)
    add("Maroon 5", "Sugar", "Maroon 5 Sugar", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Maroon 5", "Girls Like You", "Maroon 5 Girls Like You", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Maroon 5", "Payphone", "Maroon 5 Payphone", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2010s")
    add("Maroon 5", "Lost Stars", "Adam Levine Lost Stars", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Coldplay (2 tracks)
    add("Coldplay", "Yellow", "Coldplay Yellow", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2000s")
    add("Coldplay", "Viva La Vida", "Coldplay Viva La Vida", "global-pop", "band", "male-vocal", "lang-en", "mega-hit", "2000s")

    # Harry Styles (2 tracks)
    add("Harry Styles", "As It Was", "Harry Styles As It Was", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2020s")
    add("Harry Styles", "Sign of the Times", "Harry Styles Sign of the Times", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Shawn Mendes (1 track)
    add("Shawn Mendes", "Senorita", "Shawn Mendes Camila Cabello Senorita", "global-pop", "solo", "male-vocal", "lang-en", "mega-hit", "2010s")

    # Sabrina Carpenter (1 track)
    add("Sabrina Carpenter", "Espresso", "Sabrina Carpenter Espresso", "global-pop", "solo", "female-vocal", "lang-en", "mega-hit", "2020s")

    # Viral & Classic Thai Hits (45 tracks)
    add("เอิ้ก ชาลิสา", "เลือดกรุ๊ปบี", "CHRRISSA B Blood Type", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("New Country", "Stand by หล่อ", "New Country Stand by หล่อ", "luk-thung", "group", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("จินตหรา พูนลาภ", "เต่างอย", "จินตหรา พูนลาภ เต่างอย", "isan", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("พุ่มพวง ดวงจันทร์", "ขอให้รวย", "พุ่มพวง ดวงจันทร์ ขอให้รวย", "luk-thung", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("3.2.1", "รักต้องเปิด (แน่นอก)", "3.2.1 แน่นอก", "t-pop", "group", "mixed-vocal", "lang-th", "mega-hit", "2010s")
    add("พัดชา", "โอมจงรวย", "พัดชา ชนุดม โอมจงรวย", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("จ๊ะ นงผณี", "สิบสอง", "จ๊ะ นงผณี สิบสอง", "luk-thung", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("ลิลลี่ ได้หมดถ้าสดชื่น", "เลิกคุยทั้งอำเภอเพื่อเธอคนเดียว", "เลิกคุยทั้งอำเภอเพื่อเธอคนเดียว", "luk-thung", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("ลำไย ไหทองคำ", "ผู้สาวขาเลาะ", "ลำไย ไหทองคำ ผู้สาวขาเลาะ", "isan", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("ไอซ์ พาริส & แพรวา", "รักติดไซเรน", "รักติดไซเรน", "t-pop", "duo", "mixed-vocal", "lang-th", "mega-hit", "2010s")
    add("Bonnadol", "ฉลามชอบงับคุณ", "Bonnadol ฉลามชอบงับคุณ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("อูน The Sharn", "เฮอร์ไมโอน้อง", "เฮอร์ไมโอน้อง", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2020s")
    add("SPRITE x GUYGEEGEE", "ทน", "SPRITE ทน", "hip-hop", "duo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("พจน์ สุวรรณพันธ์", "มะล่องก่องแก่ง", "มะล่องก่องแก่ง", "isan", "solo", "male-vocal", "lang-th", "mega-hit", "2020s")
    add("แจ๊ส สปุ๊กนิค", "แว้นฟ้อหล่อเฟี้ยว", "แว้นฟ้อหล่อเฟี้ยว", "luk-thung", "group", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("บลูเบอร์รี่", "ชิมิ", "บลูเบอร์รี่ ชิมิ", "luk-thung", "group", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("ใบเตย อาร์สยาม", "เช็คเรทติ้ง", "ใบเตย อาร์สยาม เช็คเรทติ้ง", "luk-thung", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("หวาย", "เสียใจแต่ไม่แคร์", "หวาย เสียใจแต่ไม่แคร์", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("2002 ราตรี", "จีนี่ จ๋า", "2002 ราตรี จีนี่จ๋า", "t-pop", "group", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("แคทรียา อิงลิช", "ผีเสื้อราตรี", "แคทรียา อิงลิช ผีเสื้อราตรี", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("แคทรียา อิงลิช", "OK นะคะ", "แคทรียา อิงลิช OK นะคะ", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "2000s")
    add("คริสติน่า อากีล่าร์", "พูดอีกที", "คริสติน่า อากีล่าร์ พูดอีกที", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("Triumphs Kingdom", "ผ้าเช็ดหน้า", "Triumphs Kingdom ผ้าเช็ดหน้า", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("อ้อม สุนิสา", "ถอยดีกว่า", "อ้อม สุนิสา ถอยดีกว่า", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("ทาทา ยัง", "รบกวนมารักกัน", "ทาทา ยัง รบกวนมารักกัน", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("ทาทา ยัง", "แมลง", "ทาทา ยัง แมลง", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("ทาทา ยัง", "โอ๊ะ...โอ๊ย", "ทาทา ยัง โอ๊ะ โอ๊ย", "t-pop", "solo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("China Dolls", "หมวยนี่คะ", "China Dolls หมวยนี่คะ", "t-pop", "duo", "female-vocal", "lang-th", "mega-hit", "90s")
    add("ไอซ์ ศรัณยู", "คนใจง่าย", "ไอซ์ ศรัณยู คนใจง่าย", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("เบิร์ด ธงไชย", "แฟนจ๋า", "เบิร์ด ธงไชย แฟนจ๋า", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("โจอี้ บอย", "กะหล่ำปลี", "โจอี้ บอย กะหล่ำปลี", "hip-hop", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("วงฮันแนว", "บักแตงโม", "บักแตงโม ฮันแนว", "isan", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("เต้ย อธิบดินทร์", "งัดถั่งงัด", "งัดถั่งงัด", "isan", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("อะตอม ชนกันต์", "อ้าว", "อะตอม ชนกันต์ อ้าว", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ป้าง นครินทร์", "คนมีเสน่ห์", "ป้าง นครินทร์ คนมีเสน่ห์", "thai-rock", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ป้าง นครินทร์", "ภูมิแพ้กรุงเทพ", "ป้าง นครินทร์ ภูมิแพ้กรุงเทพ", "thai-rock", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ก๊อท จักรพันธ์", "รักข้ามคลอง", "ก๊อท จักรพันธ์ รักข้ามคลอง", "luk-thung", "solo", "male-vocal", "lang-th", "mega-hit", "90s")
    add("พี สะเดิด", "จี่หอย", "พี สะเดิด จี่หอย", "isan", "solo", "male-vocal", "lang-th", "mega-hit", "2000s")
    add("ลำเพลิน วงศกร", "ห่อหมกฮวกไปฝากป้า", "ห่อหมกฮวกไปฝากป้า", "isan", "duo", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ตู้ ดิเรก", "สาวบางโพ", "ตู้ ดิเรก สาวบางโพ", "t-pop", "solo", "male-vocal", "lang-th", "mega-hit", "80s")
    add("กระแต อาร์สยาม", "ตื๊ด", "กระแต อาร์สยาม ตื๊ด", "luk-thung", "solo", "female-vocal", "lang-th", "mega-hit", "2010s")
    add("Colorpitch", "ขัดใจ", "Colorpitch ขัดใจ", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("Mild", "ซาโยนาระ", "Mild ซาโยนาระ", "indy", "band", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("แจ๊ส สปุ๊กนิค", "มือลั่น", "แจ๊ส สปุ๊กนิค มือลั่น", "luk-thung", "group", "male-vocal", "lang-th", "mega-hit", "2010s")
    add("ปรีชา ปัดภัย", "กอดเสาเถียง", "ปรีชา ปัดภัย กอดเสาเถียง", "isan", "solo", "male-vocal", "lang-th", "mega-hit", "2010s")

    return specs


def run_pipeline():
    json_path = os.path.join(REPO_ROOT, "data", "Music_MasterData.json")
    with open(json_path, "r", encoding="utf-8") as f:
        existing_tracks = json.load(f)

    logger.info(f"Loaded existing database with {len(existing_tracks)} tracks.")

    # Deduplication sets
    existing_pairs = set()
    for t in existing_tracks:
        k = (clean_norm(t["artist"]), clean_norm(t["title"]))
        existing_pairs.add(k)

    cache = load_cache()
    specs = get_specs()

    # Step 1: Pre-fetch artist pools (bulk)
    artists_to_fetch = {}
    for sp in specs:
        art = sp["artist"]
        lang = sp["language"]
        ctry = "US" if lang in ["lang-en", "lang-kr"] else "TH"
        if art not in artists_to_fetch:
            artists_to_fetch[art] = ctry

    logger.info(f"Unique artists to query in bulk: {len(artists_to_fetch)}")

    artist_pools = {}
    for art, ctry in artists_to_fetch.items():
        cache_key = f"{ctry}:50:{art.strip().lower()}"
        if cache_key in cache:
            artist_pools[art] = cache[cache_key]
        else:
            res = fetch_itunes_query(art, country=ctry, limit=50, cache=cache)
            artist_pools[art] = res
            time.sleep(2.0)

    # Step 2: Match specs against artist pools or do individual queries
    new_records = []
    added_keys = set()
    skipped_count = 0

    for sp in specs:
        art = sp["artist"]
        tit = sp["title"]
        norm_pair = (clean_norm(art), clean_norm(tit))

        if norm_pair in existing_pairs or norm_pair in added_keys:
            logger.info(f"Skipping already existing/duplicate track: {art} - {tit}")
            skipped_count += 1
            continue

        pool = artist_pools.get(art, [])
        match = find_best_match(tit, pool)

        # If not found in pool, do targeted song search
        if not match:
            search_term = sp.get("search", f"{art} {tit}")
            ctry = "US" if sp["language"] in ["lang-en", "lang-kr"] else "TH"
            cache_key = f"{ctry}:5:{search_term.strip().lower()}"
            if cache_key in cache:
                single_res = cache[cache_key]
            else:
                single_res = fetch_itunes_query(search_term, country=ctry, limit=5, cache=cache)
                time.sleep(2.0)
            if single_res:
                match = single_res[0]

        if match:
            track_id = f"itunes_{match.get('trackId')}"
            preview_url = match.get("previewUrl", "")
            cover_url = match.get("artworkUrl100", "").replace("100x100bb.jpg", "600x600bb.jpg")
            release_date = match.get("releaseDate", "")
            try:
                release_year = int(release_date[:4]) if release_date else 2020
            except Exception:
                release_year = 2020
        else:
            # Deterministic fallback
            track_id = f"track_custom_{abs(hash(f'{art}_{tit}')) % 100000000}"
            preview_url = ""
            cover_url = ""
            release_year = 2020

        record = {
            "track_id": track_id,
            "artist": art,
            "title": tit,
            "raw_title": tit,
            "release_year": release_year,
            "fame_tier": sp["fame_tier"],
            "genre": sp["genre"],
            "artist_type": sp["artist_type"],
            "vocal_gender": sp["vocal_gender"],
            "language": sp["language"],
            "audio_preview_url": preview_url,
            "cover_image_url": cover_url,
            "era_tag": sp["era_tag"],
            "lyrics_status": "missing",
            "lyrics_source": "missing",
            "is_verified": False,
            "lyrics_hook": "",
            "missing_word": "",
            "blank_sentence": "",
            "translated_lyrics": "",
            "stem_status": "dsp-ready",
            "tags": [
                "music",
                sp["genre"],
                sp["artist_type"],
                sp["vocal_gender"],
                sp["language"],
                sp["era_tag"],
                sp["fame_tier"],
                "easy-diff" if sp["fame_tier"] == "mega-hit" else "medium-diff",
                "mode-audio-snippet",
                "mode-distorted",
                "mode-pixel-cover",
                "mode-stem"
            ]
        }
        new_records.append(record)
        added_keys.add(norm_pair)

    logger.info(f"Done processing: {len(new_records)} new records to add, {skipped_count} skipped.")

    # Combine with existing database
    full_db = existing_tracks + new_records
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(full_db, f, ensure_ascii=False, indent=2)

    logger.info(f"Saved {len(full_db)} tracks to {json_path}.")


if __name__ == "__main__":
    run_pipeline()
