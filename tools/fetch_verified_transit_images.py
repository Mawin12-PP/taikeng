#!/usr/bin/env python3
"""
Fetch and verify real Wikimedia Commons image URLs for all 64 Bangkok Transit Landmarks.
"""
import json
import re
import requests
from typing import Optional, Dict

SEARCH_QUERIES = {
    "มหาวิทยาลัยเกษตรศาสตร์ บางเขน": ["Kasetsart University Auditorium", "Kasetsart University Bangkok"],
    "เซ็นทรัล ลาดพร้าว (Central Ladprao)": ["CentralPlaza Lardprao", "Central Ladprao Bangkok"],
    "ยูเนี่ยน มอลล์ (Union Mall)": ["Union Mall Bangkok", "Union Mall Ladprao"],
    "ตลาดนัดจตุจักร (Chatuchak Weekend Market)": ["Chatuchak weekend market", "Chatuchak Market Bangkok"],
    "สวนวชิรเบญจทัศ (สวนรถไฟ)": ["Wachirabenchathat Park", "Rot Fai Park Bangkok"],
    "ตึกแดง วินเทจ จตุจักร (Bangsue Junction)": ["Chatuchak Weekend Market", "Bangsue Junction"],
    "ย่านคาเฟ่และไลฟ์สไตล์อารีย์ (Gump's Ari Community)": ["Phahon Yothin Bangkok", "Ari Bangkok street"],
    "อนุสาวรีย์ชัยสมรภูมิ (Victory Monument)": ["Victory Monument Bangkok", "Anusawari Chai Samoraphum"],
    "สยามพารากอน (Siam Paragon)": ["Siam Paragon Bangkok", "Siam Paragon Center Bangkok"],
    "สยามสแควร์วัน & สยามสเคป (Siam Square)": ["Siam Square Bangkok", "Siam Square One"],
    "วัดปทุมวนารามราชวรวิหาร": ["Wat Pathum Wanaram", "Wat Pathum Wanaram Bangkok"],
    "ศาลท้าวมหาพรหม โรงแรมเอราวัณ (Erawan Shrine)": ["Erawan Shrine Bangkok", "Phra Phrom Erawan Shrine"],
    "เซ็นทรัลเวิลด์ (CentralWorld)": ["CentralWorld Bangkok", "Central World Bangkok"],
    "เซ็นทรัล ชิดลม (Central Chidlom)": ["Central Chidlom", "Chit Lom Bangkok"],
    "เทอร์มินอล 21 อโศก (Terminal 21 Asok)": ["Terminal 21 Bangkok", "Terminal 21 Asok"],
    "สวนเบญจกิติ (โรงงานยาสูบเดิม)": ["Benjakitti Park", "Benchakitti Forest Park Bangkok"],
    "เอ็มควอเทียร์ & เอ็มโพเรียม (The EM District)": ["EmQuartier Bangkok", "The Emporium Bangkok"],
    "อุทยานเบญจสิริ": ["Benjasiri Park", "Benjasiri Park Bangkok"],
    "ท้องฟ้าจำลองกรุงเทพ": ["Bangkok Planetarium", "Science Centre for Education Bangkok"],
    "เมกาบางนา (Mega Bangna)": ["Mega Bangna", "Bang Na Bangkok"],
    "พิพิธภัณฑ์ช้างเอราวัณ": ["Erawan Museum Samut Prakan", "Erawan Museum Elephant"],
    "เมืองโบราณ สมุทรปราการ": ["Ancient Siam Samut Prakan", "Muang Boran Ancient City"],
    "หอศิลปวัฒนธรรมแห่งกรุงเทพมหานคร (BACC)": ["Bangkok Art and Culture Centre", "BACC Bangkok"],
    "สนามกีฬาแห่งชาติ (สนามศุภชลาศัย)": ["Suphachalasai Stadium", "National Stadium Bangkok"],
    "สวนลุมพินี (ประตูฝั่งพระบรมราชานุสาวรีย์ ร.6)": ["Lumphini Park Bangkok", "King Rama VI Statue Lumphini"],
    "คิงเพาเวอร์ มหานคร (SkyWalk ตึกกระจก)": ["King Power Mahanakhon", "MahaNakhon Bangkok"],
    "เอเชียทีค เดอะ ริเวอร์ฟรอนท์ (Asiatique)": ["Asiatique The Riverfront", "Asiatique Bangkok"],
    "ไอคอนสยาม (ICONSIAM)": ["ICONSIAM Bangkok", "Iconsiam Skyscrapers"],
    "ศูนย์การประชุมแห่งชาติสิริกิติ์ (QSNCC)": ["Queen Sirikit National Convention Center", "QSNCC Bangkok"],
    "สามย่าน มิตรทาวน์ (Samyan Mitrtown)": ["Samyan Mitrtown", "Sam Yan Bangkok"],
    "จุฬาลงกรณ์มหาวิทยาลัย (หอประชุมใหญ่)": ["Chulalongkorn University Auditorium", "Chulalongkorn University Main Building"],
    "วัดมังกรกมลาวาส (วัดเล่งเน่ยยี่)": ["Wat Mangkon Kamalawat", "Wat Leng Noei Yi Bangkok"],
    "มิวเซียมสยาม (Museum Siam)": ["Museum Siam Bangkok", "Museum Siam"],
    "วัดพระเชตุพนวิมลมังคลาราม (วัดโพธิ์)": ["Wat Pho Reclining Buddha", "Wat Pho Bangkok"],
    "ปากคลองตลาด (Flower Market)": ["Pak Khlong Talat", "Bangkok flower market"],
    "วัดอรุณราชวรารามราชวรมหาวิหาร": ["Wat Arun Bangkok", "Temple of Dawn Bangkok"],
    "เยาวราช (ถนนคนเดินไชน่าทาวน์)": ["Yaowarat Road Bangkok", "Chinatown Bangkok night"],
    "สถานีรถไฟกรุงเทพ (หัวลำโพง)": ["Bangkok Railway Station Hua Lamphong", "Hua Lamphong Station"],
    "ศูนย์ราชการเฉลิมพระเกียรติฯ ถนนแจ้งวัฒนะ": ["Government Complex Chaeng Watthana", "Chaeng Watthana Government Complex"],
    "อิมแพ็ค เมืองทองธานี (Impact Arena)": ["Impact Arena Muang Thong Thani", "Impact Challenger Bangkok"],
    "วัดพระศรีมหาธาตุวรมหาวิหาร บางเขน": ["Wat Phra Si Mahathat Bang Khen", "Wat Phra Sri Mahathat Bangkok"],
    "มหาวิทยาลัยรามคำแหง (หัวหมาก)": ["Ramkhamhaeng University", "Ramkhamhaeng University Bangkok"],
    "ราชมังคลากีฬาสถาน": ["Rajamangala Stadium Bangkok", "Rajamangala National Stadium"],
    "ซีคอนสแควร์ ศรีนครินทร์": ["Seacon Square Srinakarin", "Seacon Square Bangkok"],
    "ตลาดนัดรถไฟ ศรีนครินทร์": ["Rot Fai Market Srinakarin", "Train Night Market Srinakarin"],
    "สวนหลวง ร.9 (หอรัชมงคล)": ["Suan Luang Rama IX", "Rama IX Park Bangkok"],
    "พาราไดซ์ พาร์ค": ["Paradise Park Srinakarin", "Paradise Park Bangkok"],
    "ตลาดน้ำขวัญเรียม (มีนบุรี)": ["Kwan Riam Floating Market", "Min Buri Bangkok canal"],
    "เซ็นทรัลพลาซา เวสต์เกต (Central WestGate)": ["CentralPlaza WestGate", "Central Westgate Nonthaburi"],
    "อิเกีย บางใหญ่ (IKEA Bang Yai)": ["IKEA Bang Yai", "CentralPlaza WestGate Nonthaburi"],
    "เซ็นทรัลพลาซา รัตนาธิเบศร์": ["CentralPlaza Rattanathibet", "Rattanathibet Nonthaburi"],
    "กระทรวงสาธารณสุข": ["Ministry of Public Health Thailand", "MOPH Thailand Nonthaburi"],
    "ท่าเรือสะพานพระราม 5 / วัดสังฆทาน": ["Rama V Bridge Bangkok", "Chao Phraya River Nonthaburi"],
    "ท่าอากาศยานดอนเมือง (Don Mueang Airport)": ["Don Mueang International Airport", "Don Mueang Airport Terminal"],
    "ท่าอากาศยานสุวรรณภูมิ (Suvarnabhumi Airport)": ["Suvarnabhumi Airport", "Suvarnabhumi Airport Terminal Interior"],
    "สถานีกลางกรุงเทพอภิวัฒน์ (Bang Sue Grand Station)": ["Krung Thep Aphiwat Central Terminal", "Bang Sue Grand Station"],
    "ศูนย์ศิลปาชีพบางไทร (ทิศเหนือรังสิต)": ["Bang Sai Arts and Crafts Centre", "Rangsit Pathum Thani"],
    "ตลาดไท & ตลาดสี่มุมเมือง": ["Talaad Thai Pathum Thani", "Pathum Thani market"],
    "ฟิวเจอร์พาร์ค รังสิต & สเปลล์": ["Future Park Rangsit", "Zpell Future Park Rangsit"],
    "โรงพยาบาลศิริราช (Siriraj Hospital)": ["Siriraj Hospital Bangkok", "Siriraj Piyamaharajkarun Hospital"],
    "วังหลัง (ตลาดท่าวังหลัง)": ["Wang Lang Market Bangkok", "Wang Lang Pier Chao Phraya"],
    "พระปฐมเจดีย์ (นครปฐม)": ["Phra Pathommachedi Nakhon Pathom", "Phra Pathom Chedi"],
    "มหาวิทยาลัยมหิดล ศาลายา": ["Mahidol University Salaya", "Prince Mahidol Hall"],
    "พิพิธภัณฑ์ภาพยนตร์ไทย (หอภาพยนตร์ ศาลายา)": ["Film Archive Thailand Salaya", "Thai Film Archive Salaya"]
}

def search_commons_image(query: str) -> Optional[str]:
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,  # File namespace
        "gsrlimit": 4,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 960,
        "format": "json"
    }
    headers = {"User-Agent": "TriviaGameMasterBot/1.0 (dev@trivia-game.org)"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=6)
        if r.status_code != 200:
            return None
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        for pid, page in sorted(pages.items(), key=lambda x: x[1].get("index", 99)):
            info = page.get("imageinfo", [])
            if info:
                raw_thumb = info[0].get("thumburl") or info[0].get("url")
                if raw_thumb:
                    clean_url = raw_thumb.split("?")[0]
                    if any(clean_url.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]):
                        return clean_url
    except Exception as e:
        print(f"Error searching {query}: {e}")
    return None

def verify_url(url: str) -> bool:
    if not url:
        return False
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, timeout=6)
        return r.status_code == 200 and len(r.content) > 1000
    except:
        return False

def main():
    verified_map: Dict[str, str] = {}
    print(f"Resolving verified image URLs for {len(SEARCH_QUERIES)} landmarks...")

    for lm_name, queries in SEARCH_QUERIES.items():
        found_url = None
        for q in queries:
            url = search_commons_image(q)
            if url and verify_url(url):
                found_url = url
                break
        
        if not found_url:
            # Fallback to general term
            url = search_commons_image(lm_name.split("(")[0].strip() + " Bangkok")
            if url and verify_url(url):
                found_url = url

        if found_url:
            verified_map[lm_name] = found_url
            print(f" [OK] {lm_name[:30]} -> {found_url[:70]}...")
        else:
            print(f" [FAIL] {lm_name}")

    print(f"\nSuccessfully verified {len(verified_map)} / {len(SEARCH_QUERIES)} landmark images!")
    with open("scratch/verified_transit_images.json", "w", encoding="utf-8") as f:
        json.dump(verified_map, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
