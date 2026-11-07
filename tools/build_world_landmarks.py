#!/usr/bin/env python3
"""
Build 85 iconic world landmarks with 100% verified HTTP 200 Wikimedia images.
"""
import json
import requests
from typing import Dict, Any, List

WORLD_LANDMARKS_DEF: List[Dict[str, Any]] = [
    # Europe
    {"name_th": "หอไอเฟล", "name_en": "Eiffel Tower", "country": "France", "continent": "Europe", "lat": 48.8584, "lng": 2.2945, "q": "Eiffel Tower Paris"},
    {"name_th": "พิพิธภัณฑ์ลูฟวร์", "name_en": "Louvre Museum", "country": "France", "continent": "Europe", "lat": 48.8606, "lng": 2.3376, "q": "Louvre Museum Paris"},
    {"name_th": "มหาวิหารน็อทร์-ดามแห่งปารีส", "name_en": "Notre-Dame de Paris", "country": "France", "continent": "Europe", "lat": 48.8530, "lng": 2.3499, "q": "Notre Dame de Paris"},
    {"name_th": "ประตูชัยฝรั่งเศส", "name_en": "Arc de Triomphe", "country": "France", "continent": "Europe", "lat": 48.8738, "lng": 2.2950, "q": "Arc de Triomphe Paris"},
    {"name_th": "พระราชวังแวร์ซาย", "name_en": "Palace of Versailles", "country": "France", "continent": "Europe", "lat": 48.8049, "lng": 2.1204, "q": "Palace of Versailles"},
    {"name_th": "ปราสาทมองแซ็ง-มีแชล", "name_en": "Mont Saint-Michel", "country": "France", "continent": "Europe", "lat": 48.6361, "lng": -1.5115, "q": "Mont Saint-Michel"},
    {"name_th": "โคลอสเซียม", "name_en": "Colosseum", "country": "Italy", "continent": "Europe", "lat": 41.8902, "lng": 12.4922, "q": "Colosseum Rome"},
    {"name_th": "หอเอนเมืองปิซา", "name_en": "Leaning Tower of Pisa", "country": "Italy", "continent": "Europe", "lat": 43.7230, "lng": 10.3966, "q": "Leaning Tower of Pisa"},
    {"name_th": "น้ำพุเทรวี", "name_en": "Trevi Fountain", "country": "Italy", "continent": "Europe", "lat": 41.9009, "lng": 12.4833, "q": "Trevi Fountain Rome"},
    {"name_th": "มหาวิหารมิลาน (ดูโอโม)", "name_en": "Milan Cathedral (Duomo di Milano)", "country": "Italy", "continent": "Europe", "lat": 45.4642, "lng": 9.1919, "q": "Milan Cathedral Duomo"},
    {"name_th": "คลองแกรนด์คาแนล เวนิส", "name_en": "Grand Canal Venice", "country": "Italy", "continent": "Europe", "lat": 45.4371, "lng": 12.3326, "q": "Grand Canal Venice"},
    {"name_th": "มหาวิหารนักบุญเปโตร (วาติกัน)", "name_en": "St. Peter's Basilica", "country": "Vatican City", "continent": "Europe", "lat": 41.9022, "lng": 12.4539, "q": "Saint Peter's Basilica Vatican"},
    {"name_th": "หอนาฬิกาบิ๊กเบน", "name_en": "Big Ben", "country": "United Kingdom", "continent": "Europe", "lat": 51.5007, "lng": -0.1246, "q": "Big Ben London"},
    {"name_th": "ชิงช้าสวรรค์ ลอนดอนอาย", "name_en": "London Eye", "country": "United Kingdom", "continent": "Europe", "lat": 51.5033, "lng": -0.1195, "q": "London Eye Thames"},
    {"name_th": "สะพานทาวเวอร์บริดจ์", "name_en": "Tower Bridge", "country": "United Kingdom", "continent": "Europe", "lat": 51.5055, "lng": -0.0754, "q": "Tower Bridge London"},
    {"name_th": "สโตนเฮนจ์", "name_en": "Stonehenge", "country": "United Kingdom", "continent": "Europe", "lat": 51.1789, "lng": -1.8262, "q": "Stonehenge Wiltshire"},
    {"name_th": "พระราชวังบัคกิงแฮม", "name_en": "Buckingham Palace", "country": "United Kingdom", "continent": "Europe", "lat": 51.5014, "lng": -0.1419, "q": "Buckingham Palace London"},
    {"name_th": "มหาวิหารซากราดาฟามิเลีย", "name_en": "Sagrada Familia", "country": "Spain", "continent": "Europe", "lat": 41.4036, "lng": 2.1744, "q": "Sagrada Familia Barcelona"},
    {"name_th": "พระราชวังอัลฮัมบรา", "name_en": "Alhambra", "country": "Spain", "continent": "Europe", "lat": 37.1773, "lng": -3.5986, "q": "Alhambra Granada"},
    {"name_th": "ปราสาทนอยชวานชไตน์", "name_en": "Neuschwanstein Castle", "country": "Germany", "continent": "Europe", "lat": 47.5576, "lng": 10.7498, "q": "Neuschwanstein Castle Bavaria"},
    {"name_th": "ประตูบรันเดินบวร์ค", "name_en": "Brandenburg Gate", "country": "Germany", "continent": "Europe", "lat": 52.5163, "lng": 13.3777, "q": "Brandenburg Gate Berlin"},
    {"name_th": "ยอดเขาแมตเทอร์ฮอร์น", "name_en": "Matterhorn", "country": "Switzerland", "continent": "Europe", "lat": 45.9763, "lng": 7.6586, "q": "Matterhorn Switzerland"},
    {"name_th": "วิหารพาร์เธนอน (อะโครโพลิส)", "name_en": "Parthenon (Acropolis)", "country": "Greece", "continent": "Europe", "lat": 37.9715, "lng": 23.7267, "q": "Parthenon Athens"},
    {"name_th": "มหาวิหารเซนต์บาซิล", "name_en": "Saint Basil's Cathedral", "country": "Russia", "continent": "Europe", "lat": 55.7525, "lng": 37.6231, "q": "Saint Basil's Cathedral Moscow"},
    {"name_th": "มหาวิหารฮาเกียโซเฟีย", "name_en": "Hagia Sophia", "country": "Turkey", "continent": "Europe", "lat": 41.0086, "lng": 28.9802, "q": "Hagia Sophia Istanbul"},
    {"name_th": "มัสยิดสีน้ำเงิน (สุลต่านอาห์เหม็ด)", "name_en": "Blue Mosque", "country": "Turkey", "continent": "Europe", "lat": 41.0054, "lng": 28.9768, "q": "Blue Mosque Istanbul"},
    {"name_th": "หุบเขาบอลลูน คัปปาโดเกีย", "name_en": "Cappadocia Hot Air Balloons", "country": "Turkey", "continent": "Europe", "lat": 38.6431, "lng": 34.8289, "q": "Cappadocia balloons"},
    {"name_th": "สะพานชาร์ลส์", "name_en": "Charles Bridge", "country": "Czech Republic", "continent": "Europe", "lat": 50.0865, "lng": 14.4114, "q": "Charles Bridge Prague"},
    {"name_th": "พระราชวังเชินบรุนน์", "name_en": "Schönbrunn Palace", "country": "Austria", "continent": "Europe", "lat": 48.1845, "lng": 16.3122, "q": "Schonbrunn Palace Vienna"},

    # Asia
    {"name_th": "ทัชมาฮาล", "name_en": "Taj Mahal", "country": "India", "continent": "Asia", "lat": 27.1751, "lng": 78.0421, "q": "Taj Mahal Agra"},
    {"name_th": "วิหารทองคำ อมฤตสาร์", "name_en": "Golden Temple (Harmandir Sahib)", "country": "India", "continent": "Asia", "lat": 31.6200, "lng": 74.8765, "q": "Golden Temple Amritsar"},
    {"name_th": "ภูเขาไฟฟูจิ", "name_en": "Mount Fuji", "country": "Japan", "continent": "Asia", "lat": 35.3606, "lng": 138.7274, "q": "Mount Fuji Japan"},
    {"name_th": "โตเกียวทาวเวอร์", "name_en": "Tokyo Tower", "country": "Japan", "continent": "Asia", "lat": 35.6586, "lng": 139.7454, "q": "Tokyo Tower night"},
    {"name_th": "วัดคินคะคุจิ (ปราสาททอง)", "name_en": "Kinkaku-ji (Golden Pavilion)", "country": "Japan", "continent": "Asia", "lat": 35.0394, "lng": 135.7292, "q": "Kinkaku-ji Kyoto"},
    {"name_th": "เสาโทริอิกลางน้ำ ศาลเจ้าอิตสึกุชิมะ", "name_en": "Itsukushima Floating Torii Gate", "country": "Japan", "continent": "Asia", "lat": 34.2960, "lng": 132.3199, "q": "Itsukushima Shrine Torii"},
    {"name_th": "ปราสาทฮิเมจิ", "name_en": "Himeji Castle", "country": "Japan", "continent": "Asia", "lat": 34.8394, "lng": 134.6939, "q": "Himeji Castle Hyogo"},
    {"name_th": "ห้าแยกชิบูย่า", "name_en": "Shibuya Crossing", "country": "Japan", "continent": "Asia", "lat": 35.6595, "lng": 139.7004, "q": "Shibuya Crossing Tokyo"},
    {"name_th": "กำแพงเมืองจีน", "name_en": "Great Wall of China", "country": "China", "continent": "Asia", "lat": 40.4319, "lng": 116.5704, "q": "Great Wall of China Jinshanling"},
    {"name_th": "พระราชวังต้องห้าม", "name_en": "Forbidden City", "country": "China", "continent": "Asia", "lat": 39.9163, "lng": 116.3972, "q": "Forbidden City Beijing"},
    {"name_th": "สุสานกองทัพทหารดินเผา", "name_en": "Terracotta Army", "country": "China", "continent": "Asia", "lat": 34.3841, "lng": 109.2785, "q": "Terracotta Army Xi'an"},
    {"name_th": "พระราชวังคย็องบก", "name_en": "Gyeongbokgung Palace", "country": "South Korea", "continent": "Asia", "lat": 37.5796, "lng": 126.9770, "q": "Gyeongbokgung Palace Seoul"},
    {"name_th": "นครวัด", "name_en": "Angkor Wat", "country": "Cambodia", "continent": "Asia", "lat": 13.4125, "lng": 103.8670, "q": "Angkor Wat sunrise"},
    {"name_th": "มารีนาเบย์แซนด์ส", "name_en": "Marina Bay Sands", "country": "Singapore", "continent": "Asia", "lat": 1.2838, "lng": 103.8591, "q": "Marina Bay Sands Singapore"},
    {"name_th": "สิงโตพ่นน้ำ เมอร์ไลออน", "name_en": "Merlion Park", "country": "Singapore", "continent": "Asia", "lat": 1.2868, "lng": 103.8545, "q": "Merlion Singapore"},
    {"name_th": "ตึกแฝดเปโตรนาส", "name_en": "Petronas Twin Towers", "country": "Malaysia", "continent": "Asia", "lat": 3.1578, "lng": 101.7114, "q": "Petronas Towers Kuala Lumpur"},
    {"name_th": "ตึกไทเป 101", "name_en": "Taipei 101", "country": "Taiwan", "continent": "Asia", "lat": 25.0339, "lng": 121.5645, "q": "Taipei 101 tower"},
    {"name_th": "ตึกเบิร์จคาลิฟา", "name_en": "Burj Khalifa", "country": "United Arab Emirates", "continent": "Asia", "lat": 25.1972, "lng": 55.2744, "q": "Burj Khalifa Dubai"},
    {"name_th": "โรงแรมเรือใบ เบิร์จอัลอาหรับ", "name_en": "Burj Al Arab", "country": "United Arab Emirates", "continent": "Asia", "lat": 25.1412, "lng": 55.1853, "q": "Burj Al Arab Dubai"},
    {"name_th": "มัสยิดหลวงเชคซายิด", "name_en": "Sheikh Zayed Grand Mosque", "country": "United Arab Emirates", "continent": "Asia", "lat": 24.4128, "lng": 54.4750, "q": "Sheikh Zayed Grand Mosque"},
    {"name_th": "นครเพตรา", "name_en": "Petra", "country": "Jordan", "continent": "Asia", "lat": 30.3285, "lng": 35.4444, "q": "Petra Treasury Jordan"},
    {"name_th": "ทะเลเดดซี", "name_en": "Dead Sea", "country": "Jordan", "continent": "Asia", "lat": 31.5590, "lng": 35.4732, "q": "Dead Sea salt"},
    {"name_th": "ยอดเขาเอเวอเรสต์", "name_en": "Mount Everest", "country": "Nepal", "continent": "Asia", "lat": 27.9881, "lng": 86.9250, "q": "Mount Everest Himalayas"},
    {"name_th": "มหาสถูปบุโรพุทโธ", "name_en": "Borobudur", "country": "Indonesia", "continent": "Asia", "lat": -7.6079, "lng": 110.2038, "q": "Borobudur Temple Java"},
    {"name_th": "อ่าวฮาลองเบย์", "name_en": "Ha Long Bay", "country": "Vietnam", "continent": "Asia", "lat": 20.9101, "lng": 107.1839, "q": "Ha Long Bay Vietnam"},
    {"name_th": "มหาเจดีย์ชเวดากอง", "name_en": "Shwedagon Pagoda", "country": "Myanmar", "continent": "Asia", "lat": 16.7983, "lng": 96.1497, "q": "Shwedagon Pagoda Yangon"},

    # North America
    {"name_th": "อนุสาวรีย์เทพีเสรีภาพ", "name_en": "Statue of Liberty", "country": "United States", "continent": "North America", "lat": 40.6892, "lng": -74.0445, "q": "Statue of Liberty New York"},
    {"name_th": "สะพานโกลเดนเกต", "name_en": "Golden Gate Bridge", "country": "United States", "continent": "North America", "lat": 37.8199, "lng": -122.4783, "q": "Golden Gate Bridge San Francisco"},
    {"name_th": "ตึกเอ็มไพร์สเตต", "name_en": "Empire State Building", "country": "United States", "continent": "North America", "lat": 40.7484, "lng": -73.9857, "q": "Empire State Building Manhattan"},
    {"name_th": "ไทม์สแควร์", "name_en": "Times Square", "country": "United States", "continent": "North America", "lat": 40.7580, "lng": -73.9855, "q": "Times Square New York"},
    {"name_th": "เซ็นทรัลพาร์ก", "name_en": "Central Park", "country": "United States", "continent": "North America", "lat": 40.7829, "lng": -73.9654, "q": "Central Park New York City"},
    {"name_th": "แกรนด์แคนยอน", "name_en": "Grand Canyon", "country": "United States", "continent": "North America", "lat": 36.1069, "lng": -112.1129, "q": "Grand Canyon Arizona"},
    {"name_th": "ป้ายฮอลลีวูด", "name_en": "Hollywood Sign", "country": "United States", "continent": "North America", "lat": 34.1341, "lng": -118.3215, "q": "Hollywood Sign Los Angeles"},
    {"name_th": "น้ำตกไนแอการา", "name_en": "Niagara Falls", "country": "United States", "continent": "North America", "lat": 43.0896, "lng": -79.0849, "q": "Niagara Falls Horseshoe"},
    {"name_th": "อนุสรณ์สถานเขาเมานต์รัชมอร์", "name_en": "Mount Rushmore", "country": "United States", "continent": "North America", "lat": 43.8791, "lng": -103.4591, "q": "Mount Rushmore South Dakota"},
    {"name_th": "ทำเนียบขาว", "name_en": "The White House", "country": "United States", "continent": "North America", "lat": 38.8977, "lng": -77.0365, "q": "White House Washington DC"},
    {"name_th": "สะพานบรูคลิน", "name_en": "Brooklyn Bridge", "country": "United States", "continent": "North America", "lat": 40.7061, "lng": -73.9969, "q": "Brooklyn Bridge New York"},
    {"name_th": "บ่อน้ำพุร้อนสีรุ้ง เยลโลว์สโตน", "name_en": "Grand Prismatic Spring (Yellowstone)", "country": "United States", "continent": "North America", "lat": 44.5250, "lng": -110.8382, "q": "Grand Prismatic Spring Yellowstone"},
    {"name_th": "พีระมิดชิเชนอิตซา", "name_en": "Chichen Itza", "country": "Mexico", "continent": "North America", "lat": 20.6843, "lng": -88.5678, "q": "Chichen Itza El Castillo"},

    # South America
    {"name_th": "มาชูปิกชู", "name_en": "Machu Picchu", "country": "Peru", "continent": "South America", "lat": -13.1631, "lng": -72.5450, "q": "Machu Picchu Peru"},
    {"name_th": "รูปปั้นพระเยซูคริสต์ (กริชตูเรเดงโตร์)", "name_en": "Christ the Redeemer", "country": "Brazil", "continent": "South America", "lat": -22.9519, "lng": -43.2105, "q": "Christ the Redeemer Rio"},
    {"name_th": "น้ำตกอีกวาซู", "name_en": "Iguazu Falls", "country": "Argentina", "continent": "South America", "lat": -25.6953, "lng": -54.4367, "q": "Iguazu Falls Argentina Brazil"},
    {"name_th": "ทะเลเกลือซาลาร์เดออูยูนี", "name_en": "Salar de Uyuni", "country": "Bolivia", "continent": "South America", "lat": -20.1338, "lng": -67.4891, "q": "Salar de Uyuni Bolivia"},
    {"name_th": "ภูเขาเจ็ดสี วีนีกุนกา", "name_en": "Rainbow Mountain (Vinicunca)", "country": "Peru", "continent": "South America", "lat": -13.8694, "lng": -71.3030, "q": "Rainbow Mountain Vinicunca"},
    {"name_th": "รูปปั้นโมไอ เกาะอีสเตอร์", "name_en": "Moai of Easter Island", "country": "Chile", "continent": "South America", "lat": -27.1127, "lng": -109.3497, "q": "Moai Easter Island"},
    {"name_th": "คลองปานามา", "name_en": "Panama Canal", "country": "Panama", "continent": "South America", "lat": 9.0800, "lng": -79.6800, "q": "Panama Canal Miraflores Locks"},

    # Africa
    {"name_th": "มหาพีระมิดแห่งกิซา", "name_en": "Great Pyramid of Giza", "country": "Egypt", "continent": "Africa", "lat": 29.9792, "lng": 31.1342, "q": "Great Pyramid of Giza Egypt"},
    {"name_th": "มหาสฟิงซ์แห่งกิซา", "name_en": "Great Sphinx of Giza", "country": "Egypt", "continent": "Africa", "lat": 29.9753, "lng": 31.1376, "q": "Great Sphinx of Giza"},
    {"name_th": "วิหารคาร์นักแห่งลักซอร์", "name_en": "Karnak Temple", "country": "Egypt", "continent": "Africa", "lat": 25.7188, "lng": 32.6573, "q": "Karnak Temple Luxor"},
    {"name_th": "ทะเลทรายสะฮารา", "name_en": "Sahara Desert Dunes", "country": "Morocco", "continent": "Africa", "lat": 31.0802, "lng": -4.0133, "q": "Sahara Desert dunes Erg Chebbi"},
    {"name_th": "ภูเขาโต๊ะ (เทเบิลเมาน์เทน)", "name_en": "Table Mountain", "country": "South Africa", "continent": "Africa", "lat": -33.9628, "lng": 18.4098, "q": "Table Mountain Cape Town"},
    {"name_th": "น้ำตกวิกตอเรีย", "name_en": "Victoria Falls", "country": "Zambia", "continent": "Africa", "lat": -17.9243, "lng": 25.8572, "q": "Victoria Falls Zambezi"},
    {"name_th": "ยอดเขาคิลิมันจาโร", "name_en": "Mount Kilimanjaro", "country": "Tanzania", "continent": "Africa", "lat": -3.0674, "lng": 37.3556, "q": "Mount Kilimanjaro peak"},

    # Oceania
    {"name_th": "ซิดนีย์โอเปราเฮาส์", "name_en": "Sydney Opera House", "country": "Australia", "continent": "Oceania", "lat": -33.8568, "lng": 151.2153, "q": "Sydney Opera House Australia"},
    {"name_th": "โขดหินศักดิ์สิทธิ์ อุลูรู", "name_en": "Uluru (Ayers Rock)", "country": "Australia", "continent": "Oceania", "lat": -25.3444, "lng": 131.0369, "q": "Uluru Ayers Rock Australia"},
    {"name_th": "แนวปะการังเกรตแบร์ริเออร์รีฟ", "name_en": "Great Barrier Reef", "country": "Australia", "continent": "Oceania", "lat": -18.2871, "lng": 147.6992, "q": "Great Barrier Reef aerial"},
]

def search_commons(query: str) -> str:
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 3,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 960,
        "format": "json"
    }
    headers = {"User-Agent": "TriviaWorldLandmarksBot/1.0 (dev@trivia.com)"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=6)
        if r.status_code == 200:
            pages = r.json().get("query", {}).get("pages", {})
            for pid, page in sorted(pages.items(), key=lambda x: x[1].get("index", 99)):
                info = page.get("imageinfo", [])
                if info:
                    thumb = info[0].get("thumburl")
                    if thumb:
                        clean_url = thumb.split("?")[0]
                        res = requests.get(clean_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
                        if res.status_code == 200 and len(res.content) > 1000:
                            return clean_url
    except Exception as e:
        print(f"Error {query}: {e}")
    return ""

def main():
    print(f"Resolving verified images for {len(WORLD_LANDMARKS_DEF)} World Landmarks...")
    final_list = []
    failed = []

    for i, lm in enumerate(WORLD_LANDMARKS_DEF, 1):
        q = lm.pop("q")
        img_url = search_commons(q)
        if not img_url:
            # Fallback to English name
            img_url = search_commons(lm["name_en"])

        if img_url:
            lm["image_url"] = img_url
            final_list.append(lm)
            print(f" [{i:2d}/{len(WORLD_LANDMARKS_DEF)}] OK: {lm['name_th']} ({lm['name_en']})")
        else:
            failed.append(lm["name_en"])
            print(f" [{i:2d}/{len(WORLD_LANDMARKS_DEF)}] FAIL: {lm['name_th']}")

    print(f"\nFinal: {len(final_list)} OK, {len(failed)} Failed")
    with open("scratch/verified_world_landmarks.json", "w", encoding="utf-8") as f:
        json.dump(final_list, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
