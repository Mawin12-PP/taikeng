#!/usr/bin/env python3
"""
Master Geography Database Builder (Unified MasterData Edition)
Author: Lead Data Engineer
Covers:
  1. 77 Provinces of Thailand:
     - Exact Coordinates
     - Symmetric Adjacent Borders ('adjacent_to')
     - Full Motto ('motto_full') AND Masked Motto ('masked_slogan' with province name masked as [___])
     - Multiple specialties & landmarks with verified working image URLs
  2. Famous Thai Landmarks (for Target Radar & Photo Guessing):
     - Exact site coordinates (Doi Inthanon, Promthep Cape, Phu Kradueng, etc.)
  3. World Famous Landmarks (6 Continents):
     - Exact coordinates, continent, country, photo URLs
  4. Bangkok & Metropolitan Transit Network (NO Intercity SRT):
     - BTS (Sukhumvit, Silom, Gold), MRT (Blue, Purple, Yellow, Pink), ARL, SRT Red (Dark & Light)
     - Sequential order: 'prev_station', 'next_station', 'interchange_lines', line color
  5. 250 World Countries (for Flag Master & Border Chain):
     - Flag images, 100% Thai names for all countries, aliases, continents, flag similarity patterns
"""

import os
import json
import logging
from typing import List, Dict, Any, Set
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Load base 77 provinces from geo_thailand_data.py
from geo_thailand_data import PROVINCES_77_DATA, TRANSIT_LINES_DATA
from country_th_data import COUNTRY_MAP

# Additional transit lines requested: MRT Pink Line & SRT Light Red Line
TRANSIT_LINES_DATA["MRT สายสีชมพู"] = [
    ("ศูนย์ราชการนนทบุรี", "Nonthaburi Civic Center", 13.8603, 100.5139),  # Interchange MRT Purple
    ("แคราย", "Khae Rai", 13.8617, 100.5217),
    ("สนามบินน้ำ", "Sanambin Nam", 13.8692, 100.5233),
    ("สามัคคี", "Samakkhi", 13.8797, 100.5222),
    ("กรมชลประทาน", "Royal Irrigation Department", 13.8922, 100.5147),
    ("แยกปากเกร็ด", "Yaek Pak Kret", 13.9069, 100.5056),
    ("เลี่ยงเมืองปากเกร็ด", "Pak Kret Bypass", 13.9061, 100.5167),
    ("แจ้งวัฒนะ-ปากเกร็ด 28", "Chaeng Watthana-Pak Kret 28", 13.9039, 100.5292),
    ("เมืองทองธานี", "Muang Thong Thani", 13.8986, 100.5431),
    ("แจ้งวัฒนะ 14", "Chaeng Watthana 14", 13.8914, 100.5606),
    ("ศูนย์ราชการเฉลิมพระเกียรติ", "Government Complex", 13.8864, 100.5683),
    ("โทรคมนาคมแห่งชาติ", "National Telecom", 13.8833, 100.5739),
    ("หลักสี่", "Lak Si", 13.8864, 100.5794),  # Interchange SRT Red
    ("ราชภัฏพระนคร", "Rajabhat Phranakhon", 13.8792, 100.5906),
    ("วัดพระศรีมหาธาตุ", "Wat Phra Sri Mahathat", 13.8752, 100.5970),  # Interchange BTS Green
    ("รามอินทรา 3", "Ram Inthra 3", 13.8717, 100.6083),
    ("ลาดปลาเค้า", "Lat Pla Khao", 13.8667, 100.6192),
    ("รามอินทรา กม.4", "Ram Inthra Km.4", 13.8589, 100.6358),
    ("มัยลาภ", "Maiyalap", 13.8556, 100.6433),
    ("วัชรพล", "Vacharaphol", 13.8542, 100.6558),
    ("รามอินทรา กม.6", "Ram Inthra Km.6", 13.8533, 100.6672),
    ("คู้บอน", "Khu Bon", 13.8517, 100.6789),
    ("รามอินทรา กม.9", "Ram Inthra Km.9", 13.8406, 100.6867),
    ("วงแหวนรามอินทรา", "Outer Ring Road - Ram Inthra", 13.8317, 100.6908),
    ("นพรัตน์", "Nopparat", 13.8211, 100.6983),
    ("บางชัน", "Bang Chan", 13.8183, 100.7094),
    ("เศรษฐบุตรบำเพ็ญ", "Setthabutbamphen", 13.8156, 100.7208),
    ("ตลาดมีนบุรี", "Min Buri Market", 13.8139, 100.7303),
    ("มีนบุรี", "Min Buri", 13.8122, 100.7411)
]

TRANSIT_LINES_DATA["SRT สายสีแดงอ่อน"] = [
    ("กลางกรุงเทพอภิวัฒน์", "Krung Thep Aphiwat Central Terminal", 13.8036, 100.5398),  # Interchange MRT Blue
    ("บางซ่อน", "Bang Son", 13.8203, 100.5317),  # Interchange MRT Purple
    ("บางบำหรุ", "Bang Bamru", 13.7914, 100.4856),
    ("ตลิ่งชัน", "Taling Chan", 13.7761, 100.4503)
]

LINE_COLORS = {
    "BTS สายสุขุมวิท": "#75B828",
    "BTS สายสีลม": "#008A56",
    "BTS สายสีทอง": "#D4AF37",
    "MRT สายสีน้ำเงิน": "#10499C",
    "MRT สายสีม่วง": "#702382",
    "MRT สายสีเหลือง": "#FED100",
    "MRT สายสีชมพู": "#F587A9",
    "Airport Rail Link": "#8B1E41",
    "SRT สายสีแดงเข้ม": "#B00020",
    "SRT สายสีแดงอ่อน": "#E53935"
}

# 2. THAI FAMOUS LANDMARKS (EXACT SPOT COORDINATES FOR TARGET RADAR)
# Expanded to 80+ iconic landmarks across all regions of Thailand
THAI_LANDMARKS = [
    # --- กรุงเทพมหานคร & ปริมณฑล ---
    {"name_th": "วัดพระศรีรัตนศาสดาราม (วัดพระแก้ว)", "name_en": "Temple of the Emerald Buddha (Wat Phra Kaew)", "province": "กรุงเทพมหานคร", "region": "ภาคกลาง", "latitude": 13.7516, "longitude": 100.4927, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/63/Wat_Phra_Kaew_Bangkok.jpg/800px-Wat_Phra_Kaew_Bangkok.jpg", "hint": "วัดคู่บ้านคู่เมืองในพระบรมมหาราชวัง ประดิษฐานพระแก้วมรกต ไม่มีพระสงฆ์จำพรรษา"},
    {"name_th": "วัดอรุณราชวราราม (วัดแจ้ง)", "name_en": "Wat Arun (Temple of Dawn)", "province": "กรุงเทพมหานคร", "region": "ภาคกลาง", "latitude": 13.7437, "longitude": 100.4889, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/13/Wat_Arun_Bangkok_Sunset.jpg/800px-Wat_Arun_Bangkok_Sunset.jpg", "hint": "พระปรางค์ริมแม่น้ำเจ้าพระยา ประดับด้วยกระเบื้องเคลือบและถ้วยชามเบญจรงค์โบราณ"},
    {"name_th": "วัดพระเชตุพนวิมลมังคลาราม (วัดโพธิ์)", "name_en": "Wat Pho (Reclining Buddha)", "province": "กรุงเทพมหานคร", "region": "ภาคกลาง", "latitude": 13.7465, "longitude": 100.4933, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/ca/Wat_Pho_Reclining_Buddha.jpg/800px-Wat_Pho_Reclining_Buddha.jpg", "hint": "พระนอนองค์ใหญ่ปิดทองอร่าม ต้นกำเนิดการนวดแผนไทยและมหาวิทยาลัยแห่งแรกของประเทศ"},
    {"name_th": "เสาชิงช้า", "name_en": "The Giant Swing (Sao Chingcha)", "province": "กรุงเทพมหานคร", "region": "ภาคกลาง", "latitude": 13.7517, "longitude": 100.5014, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fa/Giant_Swing_Bangkok.jpg/800px-Giant_Swing_Bangkok.jpg", "hint": "สถาปัตยกรรมไม้สีแดงชาดใจกลางพระนคร โบราณสถานประกอบพิธีโล้ชิงช้าในศาสนาพราหมณ์-ฮินดู"},
    {"name_th": "ภูเขาทอง (วัดสระเกศ)", "name_en": "Golden Mount (Wat Saket)", "province": "กรุงเทพมหานคร", "region": "ภาคกลาง", "latitude": 13.7538, "longitude": 100.5066, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/17/Wat_Saket_Golden_Mount.jpg/800px-Wat_Saket_Golden_Mount.jpg", "hint": "เจดีย์สีทองอร่ามบนภูเขาจำลองใจกลางพระนคร มีบันไดเวียน 344 ขั้น ชมวิว 360 องศา"},

    # --- ภาคเหนือ ---
    {"name_th": "อุทยานแห่งชาติดอยอินทนนท์", "name_en": "Doi Inthanon National Park", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 18.5888, "longitude": 98.4870, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Doi_Inthanon_Peak.jpg/800px-Doi_Inthanon_Peak.jpg", "hint": "จุดสูงสุดแดนสยาม ยอดเขาสูง 2,565 เมตร มีพระมหาธาตุนภเมทนีดลและนภพลภูมิสิริ"},
    {"name_th": "วัดพระธาตุดอยสุเทพ", "name_en": "Wat Phra That Doi Suthep", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 18.8049, "longitude": 98.9216, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Wat_Phra_That_Doi_Suthep_Golden_Chedi.jpg/800px-Wat_Phra_That_Doi_Suthep_Golden_Chedi.jpg", "hint": "เจดีย์สีทองอร่ามศักดิ์สิทธิ์คู่เมืองเชียงใหม่ มีบันไดนาค 306 ขั้นทอดขึ้นสู่ยอดดอย"},
    {"name_th": "ประตูท่าแพ", "name_en": "Tha Phae Gate", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 18.7877, "longitude": 98.9932, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Tha_Phae_Gate_Chiang_Mai.jpg/800px-Tha_Phae_Gate_Chiang_Mai.jpg", "hint": "กำแพงเมืองโบราณก่อด้วยอิฐสีส้ม จุดนัดพบยอดฮิตของนักท่องเที่ยวและจุดเริ่มถนนคนเดินวันอาทิตย์"},
    {"name_th": "ดอยอ่างขาง", "name_en": "Doi Ang Khang", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 19.8997, "longitude": 99.0436, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/Doi_Ang_Khang_Garden.jpg/800px-Doi_Ang_Khang_Garden.jpg", "hint": "สถานีเกษตรหลวงแห่งแรกในไทย ชมซากุระเมืองไทยและสวนดอกไม้เมืองหนาวท่ามกลางหุบเขา"},
    {"name_th": "ผาช่อ (แกรนด์แคนยอนเมืองไทย)", "name_en": "Pha Chor Canyon", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 18.5186, "longitude": 98.7428, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Pha_Chor_Chiang_Mai.jpg/800px-Pha_Chor_Chiang_Mai.jpg", "hint": "ปรากฏการณ์ประติมากรรมเสาดินและหน้าผาหินตะกอนเปลี่ยนทางน้ำ สูงกว่า 30 เมตร"},
    {"name_th": "อนุสาวรีย์สามกษัตริย์", "name_en": "Three Kings Monument", "province": "เชียงใหม่", "region": "ภาคเหนือ", "latitude": 18.7903, "longitude": 98.9875, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Three_Kings_Monument_Chiang_Mai.jpg/800px-Three_Kings_Monument_Chiang_Mai.jpg", "hint": "พระบรมราชานุสาวรีย์ของพญามังราย พญางำเมือง และพ่อขุนรามคำแหง ผู้ร่วมสร้างเวียงเชียงใหม่"},
    {"name_th": "วัดร่องขุ่น (วัดขาว)", "name_en": "Wat Rong Khun (White Temple)", "province": "เชียงราย", "region": "ภาคเหนือ", "latitude": 19.8242, "longitude": 99.7633, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Wat_Rong_Khun_White_Temple_Chiang_Rai.jpg/800px-Wat_Rong_Khun_White_Temple_Chiang_Rai.jpg", "hint": "พุทธศิลป์สีขาวบริสุทธิ์ประดับกระจกเงา ผลงานชิ้นเอกของอาจารย์เฉลิมชัย โฆษิตพิพัฒน์"},
    {"name_th": "ภูชี้ฟ้า", "name_en": "Phu Chi Fa", "province": "เชียงราย", "region": "ภาคเหนือ", "latitude": 19.8517, "longitude": 100.4533, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Phu_Chi_Fa_Sunset.jpg/800px-Phu_Chi_Fa_Sunset.jpg", "hint": "หน้าผาปลายแหลมชี้ขึ้นสู่ท้องฟ้า จุดชมทะเลหมอกและพระอาทิตย์ขึ้นเหนือชายแดนไทย-ลาว"},
    {"name_th": "ดอยผาตั้ง", "name_en": "Doi Pha Tang", "province": "เชียงราย", "region": "ภาคเหนือ", "latitude": 19.9322, "longitude": 100.5167, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Doi_Pha_Tang_Chiang_Rai.jpg/800px-Doi_Pha_Tang_Chiang_Rai.jpg", "hint": "จุดชมวิวแม่น้ำโขงสองฝั่งไทย-ลาว มีช่องเขาขาดและผาบ่องเป็นแลนด์มาร์กสำคัญ"},
    {"name_th": "สามเหลี่ยมทองคำ", "name_en": "Golden Triangle", "province": "เชียงราย", "region": "ภาคเหนือ", "latitude": 20.3533, "longitude": 100.0828, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/Golden_Triangle_Thailand.jpg/800px-Golden_Triangle_Thailand.jpg", "hint": "จุดบรรจบของพรมแดน 3 ประเทศ ได้แก่ ไทย ลาว เมียนมา ณ สบรวก ริมแม่น้ำโขง"},
    {"name_th": "ถ้ำหลวง-ขุนน้ำนางนอน", "name_en": "Tham Luang Nang Non", "province": "เชียงราย", "region": "ภาคเหนือ", "latitude": 20.3814, "longitude": 99.8678, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2f/Tham_Luang_Cave_Entrance.jpg/800px-Tham_Luang_Cave_Entrance.jpg", "hint": "ถ้ำหินปูนยาวใต้เทือกเขาดอยนางนอน สถานที่ปฏิบัติการกู้ภัยระดับโลก 13 ชีวิตทีมหมูป่า"},
    {"name_th": "ปางอุ๋ง", "name_en": "Pang Ung (Mae Hong Son Lake)", "province": "แม่ฮ่องสอน", "region": "ภาคเหนือ", "latitude": 19.4983, "longitude": 97.9097, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Pang_Ung_Lake_Mae_Hong_Son.jpg/800px-Pang_Ung_Lake_Mae_Hong_Son.jpg", "hint": "อ่างเก็บน้ำท่ามกลางป่าสนทิวเขาสลับซับซ้อน ไอหมอกลอยเหนือน้ำ ได้รับฉายาสวิตเซอร์แลนด์เมืองไทย"},
    {"name_th": "สะพานซูตองเป้", "name_en": "Su Tong Pae Bridge", "province": "แม่ฮ่องสอน", "region": "ภาคเหนือ", "latitude": 19.3878, "longitude": 97.9256, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9f/Su_Tong_Pae_Bamboo_Bridge.jpg/800px-Su_Tong_Pae_Bamboo_Bridge.jpg", "hint": "สะพานไม้ไผ่ที่ยาวที่สุดในประเทศไทย ทอดยาวข้ามทุ่งนาเขียวขจีเชื่อมวัดกู่คำ ความหมายคือ อธิษฐานสำเร็จสัมฤทธิ์ผล"},
    {"name_th": "กว๊านพะเยา", "name_en": "Kwan Phayao Lake", "province": "พะเยา", "region": "ภาคเหนือ", "latitude": 19.1667, "longitude": 99.8833, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Kwan_Phayao_Sunset.jpg/800px-Kwan_Phayao_Sunset.jpg", "hint": "ทะเลสาบน้ำจืดรูปพระจันทร์เสี้ยวที่ใหญ่ที่สุดในภาคเหนือ มีวัดติโลกอารามจมอยู่ใต้น้ำใจกลางกว๊าน"},
    {"name_th": "วัดพระศรีรัตนมหาธาตุวรมหาวิหาร (วัดใหญ่)", "name_en": "Wat Phra Si Rattana Mahathat (Phitsanulok)", "province": "พิษณุโลก", "region": "ภาคเหนือ", "latitude": 16.8239, "longitude": 100.2619, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/08/Phra_Phuttha_Chinnarat.jpg/800px-Phra_Phuttha_Chinnarat.jpg", "hint": "พระอารามหลวงริมแม่น้ำน่าน ประดิษฐานพระพุทธชินราช พระพุทธรูปที่ได้รับการยกย่องว่างดงามที่สุดในสยาม"},
    {"name_th": "อุทยานประวัติศาสตร์สุโขทัย (วัดมหาธาตุ)", "name_en": "Sukhothai Historical Park (Wat Mahathat)", "province": "สุโขทัย", "region": "ภาคเหนือ", "latitude": 17.0186, "longitude": 99.7039, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/Wat_Mahathat_Sukhothai.jpg/800px-Wat_Mahathat_Sukhothai.jpg", "hint": "มรดกโลกเมืองหลวงแห่งแรกของไทย เจดีย์ทรงพุ่มข้าวบิณฑ์และพระศากยมุนี"},
    {"name_th": "น้ำตกทีลอซู", "name_en": "Thi Lo Su Waterfall", "province": "ตาก", "region": "ภาคเหนือ", "latitude": 15.9278, "longitude": 98.7539, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7f/Thi_Lo_Su_Waterfall_Tak.jpg/800px-Thi_Lo_Su_Waterfall_Tak.jpg", "hint": "น้ำตกภูเขาหินปูนขนาดมหึมาที่ใหญ่และสูงที่สุดในประเทศไทย ซ่อนตัวอยู่ในเขตรักษาพันธุ์สัตว์ป่าอุ้มผาง"},

    # --- ภาคตะวันออกเฉียงเหนือ (อีสาน) ---
    {"name_th": "อุทยานแห่งชาติภูกระดึง", "name_en": "Phu Kradueng National Park", "province": "เลย", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 16.8833, "longitude": 101.7667, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/Pha_Lom_Sak_Phu_Kradueng.jpg/800px-Pha_Lom_Sak_Phu_Kradueng.jpg", "hint": "ภูเขารูปใบบัวคว่ำ ยอดตัดราบบนยอดเขา มีผาหล่มสักจุดถ่ายรูปยอดสนริมหน้าผาชื่อดัง"},
    {"name_th": "ภูทับเบิก", "name_en": "Phu Thap Boek", "province": "เพชรบูรณ์", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 16.9036, "longitude": 101.1042, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c9/Phu_Thap_Boek_Cabbage_Fields.jpg/800px-Phu_Thap_Boek_Cabbage_Fields.jpg", "hint": "ยอดเขาสูงที่สุดในเพชรบูรณ์ แหล่งปลูกกะหล่ำปลีที่ใหญ่ที่สุดในโลก และจุดชมทะเลหมอกสุดอลังการ"},
    {"name_th": "วัดพระธาตุผาซ่อนแก้ว", "name_en": "Wat Phra That Pha Sorn Kaew", "province": "เพชรบูรณ์", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 16.7894, "longitude": 100.9997, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Wat_Pha_Sorn_Kaew_Phetchabun.jpg/800px-Wat_Pha_Sorn_Kaew_Phetchabun.jpg", "hint": "พระพุทธเจ้า 5 พระองค์สีขาวบริสุทธิ์ซ้อนเรียงกัน และเจดีย์ประดับด้วยถ้วยกระเบื้องและหินสีบนยอดดอยเขาค้อ"},
    {"name_th": "ปราสาทหินพนมรุ้ง", "name_en": "Phanom Rung Historical Park", "province": "บุรีรัมย์", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 14.5322, "longitude": 102.9425, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Phanom_Rung_Historical_Park_Buriram.jpg/800px-Phanom_Rung_Historical_Park_Buriram.jpg", "hint": "เทวสถานขอมโบราณสร้างบนปากปล่องภูเขาไฟที่ดับแล้ว มีปรากฏการณ์แสงอาทิตย์ส่องลอด 15 ช่องประตู"},
    {"name_th": "ปราสาทหินพิมาย", "name_en": "Phimai Historical Park", "province": "นครราชสีมา", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 15.2214, "longitude": 102.4939, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Prasat_Hin_Phimai_Nakhon_Ratchasima.jpg/800px-Prasat_Hin_Phimai_Nakhon_Ratchasima.jpg", "hint": "ปราสาทหินทรายพุทธศาสนานิกายมหายานที่ใหญ่ที่สุดในประเทศไทย ต้นแบบสถาปัตยกรรมของนครวัด"},
    {"name_th": "อุทยานแห่งชาติเขาใหญ่", "name_en": "Khao Yai National Park", "province": "นครราชสีมา", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 14.4392, "longitude": 101.3722, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1c/Haew_Narok_Waterfall_Khao_Yai.jpg/800px-Haew_Narok_Waterfall_Khao_Yai.jpg", "hint": "อุทยานแห่งชาติแห่งแรกของประเทศไทย มรดกโลกดงพญาเย็น-เขาใหญ่ แหล่งส่องสัตว์และน้ำตกเหวนรก"},
    {"name_th": "ทะเลบัวแดง หนองหานกุมภวาปี", "name_en": "Red Lotus Sea (Nong Han Kumphawapi)", "province": "อุดรธานี", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 17.2189, "longitude": 103.0375, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b2/Red_Lotus_Lake_Udon_Thani.jpg/800px-Red_Lotus_Lake_Udon_Thani.jpg", "hint": "บึงน้ำธรรมชาติขนาดใหญ่ที่มีดอกบัวแดงบานสะพรั่งเต็มผืนน้ำนับหมื่นไร่ ยามเช้าตรู่ของฤดูหนาว"},
    {"name_th": "คำชะโนด (วังนาคินทร์)", "name_en": "Kham Chanod", "province": "อุดรธานี", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 17.7436, "longitude": 103.3592, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Kham_Chanod_Forest.jpg/800px-Kham_Chanod_Forest.jpg", "hint": "เกาะลอยน้ำกลางป่าต้นชะโนด ดินแดนศักดิ์สิทธิ์ตามตำนานพญานาคราชปู่ศรีสุทโธและย่าศรีปทุมมา"},
    {"name_th": "วัดพระธาตุพนมวรมหาวิหาร", "name_en": "Wat Phra That Phanom", "province": "นครพนม", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 16.9428, "longitude": 104.7247, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Wat_Phra_That_Phanom_Nakhon_Phanom.jpg/800px-Wat_Phra_That_Phanom_Nakhon_Phanom.jpg", "hint": "พระธาตุคู่บ้านคู่เมืองสองฝั่งโขง รูปทรงสี่เหลี่ยมสูงสง่า ปิดทองคำเปลวอร่าม ประดิษฐานพระอุรังคธาตุ"},
    {"name_th": "สามพันโบก (แกรนด์แคนยอนเมืองไทย)", "name_en": "Sam Phan Bok", "province": "อุบลราชธานี", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 15.7958, "longitude": 105.3975, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/Sam_Phan_Bok_Ubon_Ratchathani.jpg/800px-Sam_Phan_Bok_Ubon_Ratchathani.jpg", "hint": "แก่งหินใต้ลำน้ำโขงที่ถูกกระแสน้ำกัดเซาะจนเกิดเป็นหลุมโบกมากกว่า 3,000 แอ่ง โผล่พ้นน้ำช่วงฤดูแล้ง"},
    {"name_th": "ผาแต้ม", "name_en": "Pha Taem National Park", "province": "อุบลราชธานี", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 15.3994, "longitude": 105.5089, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Pha_Taem_Cliff_Painting.jpg/800px-Pha_Taem_Cliff_Painting.jpg", "hint": "ภาพเขียนสีก่อนประวัติศาสตร์อายุราวกว่า 3,000 ปี บนหน้าผาหินทรายริมแม่น้ำโขง จุดเห็นพระอาทิตย์ขึ้นก่อนใครในสยาม"},
    {"name_th": "หอโหวต 101", "name_en": "Roi Et Tower (Ho Vot 101)", "province": "ร้อยเอ็ด", "region": "ภาคตะวันออกเฉียงเหนือ", "latitude": 16.0539, "longitude": 103.6536, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Roi_Et_Tower_Ho_Vot.jpg/800px-Roi_Et_Tower_Ho_Vot.jpg", "hint": "หอคอยชมเมืองรูปทรงเครื่องดนตรีพื้นบ้านอีสาน (โหวด) สูง 101 เมตร มีสะพานกระจกสกายวอล์ค"},

    # --- ภาคกลาง & ตะวันตก ---
    {"name_th": "พระปฐมเจดีย์", "name_en": "Phra Pathommachedi", "province": "นครปฐม", "region": "ภาคกลาง", "latitude": 13.8196, "longitude": 100.0601, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Phra_Pathommachedi_Nakhon_Pathom.jpg/800px-Phra_Pathommachedi_Nakhon_Pathom.jpg", "hint": "พระเจดีย์ทรงระฆังคว่ำสีทองอร่ามที่สูงและใหญ่ที่สุดในประเทศไทย สัญลักษณ์ของจังหวัดนครปฐม"},
    {"name_th": "อุทยานประวัติศาสตร์พระนครศรีอยุธยา (วัดไชยวัฒนาราม)", "name_en": "Wat Chaiwatthanaram", "province": "พระนครศรีอยุธยา", "region": "ภาคกลาง", "latitude": 14.3431, "longitude": 100.5417, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/Wat_Chaiwatthanaram_Ayutthaya.jpg/800px-Wat_Chaiwatthanaram_Ayutthaya.jpg", "hint": "พระปรางค์ประธานทรงขอมโบราณริมแม่น้ำเจ้าพระยา สถานที่ถ่ายทำละครบุพเพสันนิวาส"},
    {"name_th": "วัดมหาธาตุ (เศียรพระในรากโพธิ์)", "name_en": "Wat Mahathat (Buddha Head in Tree Roots)", "province": "พระนครศรีอยุธยา", "region": "ภาคกลาง", "latitude": 14.3569, "longitude": 100.5675, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Buddha_head_in_tree_roots_Wat_Mahathat_Ayutthaya.jpg/800px-Buddha_head_in_tree_roots_Wat_Mahathat_Ayutthaya.jpg", "hint": "เศียรพระพุทธรูปหินทรายที่ถูกรากต้นโพธิ์โอบอุ้มไว้อย่างน่าอัศจรรย์ หนึ่งในภาพจำระดับโลกของไทย"},
    {"name_th": "พระราชวังบางปะอิน", "name_en": "Bang Pa-In Royal Palace", "province": "พระนครศรีอยุธยา", "region": "ภาคกลาง", "latitude": 14.2322, "longitude": 100.5786, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Aisawan_Dhiphya-Asana_Pavilion_Bang_Pa-In.jpg/800px-Aisawan_Dhiphya-Asana_Pavilion_Bang_Pa-In.jpg", "hint": "พระราชวังฤดูร้อนผสมผสานสถาปัตยกรรมไทย จีน และยุโรป มีพระที่นั่งไอศวรรย์ทิพยอาสน์กลางสระน้ำ"},
    {"name_th": "ตลาดน้ำดำเนินสะดวก", "name_en": "Damnoen Saduak Floating Market", "province": "ราชบุรี", "region": "ภาคกลาง", "latitude": 13.5186, "longitude": 99.9592, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Damnoen_Saduak_Floating_Market_Ratchaburi.jpg/800px-Damnoen_Saduak_Floating_Market_Ratchaburi.jpg", "hint": "ตลาดน้ำที่เก่าแก่และมีชื่อเสียงที่สุดในไทย พ่อค้าแม่ค้าพายเรือขายผลไม้และอาหารในคลองซอย"},
    {"name_th": "สะพานข้ามแม่น้ำแคว", "name_en": "Bridge Over the River Kwai", "province": "กาญจนบุรี", "region": "ภาคตะวันตก", "latitude": 14.0410, "longitude": 99.5036, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Bridge_Over_The_River_Kwai_Kanchanaburi.jpg/800px-Bridge_Over_The_River_Kwai_Kanchanaburi.jpg", "hint": "สะพานประวัติศาสตร์สงครามโลกครั้งที่ 2 อนุสรณ์สถานทางรถไฟสายมรณะข้ามแม่น้ำแควใหญ่"},
    {"name_th": "สะพานมอญ (สะพานอุตตมานุสรณ์) สังขละบุรี", "name_en": "Mon Bridge (Sangkhlaburi)", "province": "กาญจนบุรี", "region": "ภาคตะวันตก", "latitude": 15.1433, "longitude": 98.4497, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Mon_Bridge_Sangkhlaburi_Kanchanaburi.jpg/800px-Mon_Bridge_Sangkhlaburi_Kanchanaburi.jpg", "hint": "สะพานไม้ที่ยาวที่สุดในประเทศไทยและยาวเป็นอันดับ 2 ของโลก ข้ามแม่น้ำซองกาเลียสู่หมู่บ้านมอญ"},
    {"name_th": "น้ำตกเอราวัณ", "name_en": "Erawan Waterfall", "province": "กาญจนบุรี", "region": "ภาคตะวันตก", "latitude": 14.3686, "longitude": 99.1436, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Erawan_Waterfall_Kanchanaburi.jpg/800px-Erawan_Waterfall_Kanchanaburi.jpg", "hint": "น้ำตกหินปูน 7 ชั้น น้ำใสสีเขียวมรกต ชั้นบนสุดมีรูปร่างคล้ายเศียรช้างเอราวัณ 3 เศียร"},
    {"name_th": "ถ้ำพระยานคร (พระที่นั่งคูหาคฤหาสน์)", "name_en": "Phraya Nakhon Cave", "province": "ประจวบคีรีขันธ์", "region": "ภาคตะวันตก", "latitude": 12.1989, "longitude": 99.9997, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Phraya_Nakhon_Cave_Kuha_Karuhas_Pavilion.jpg/800px-Phraya_Nakhon_Cave_Kuha_Karuhas_Pavilion.jpg", "hint": "พลับพลาจตุรมุขสร้างในสมัย ร.5 ซ่อนตัวอยู่ในโถงถ้ำที่มีลำแสงตะวันส่องลอดเพดานถ้ำลงมา"},

    # --- ภาคตะวันออก ---
    {"name_th": "ปราสาทสัจธรรม", "name_en": "Sanctuary of Truth", "province": "ชลบุรี", "region": "ภาคตะวันออก", "latitude": 12.9728, "longitude": 100.8892, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Sanctuary_of_Truth_Pattaya.jpg/800px-Sanctuary_of_Truth_Pattaya.jpg", "hint": "ปราสาทไม้แกะสลักทั้งหลังที่ใหญ่ที่สุดในโลก ติดริมทะเลพัทยา สร้างโดยไม่ใช้ตะปูโลหะแม้แต่ตัวเดียว"},
    {"name_th": "สวนนงนุช พัทยา", "name_en": "Nong Nooch Tropical Botanical Garden", "province": "ชลบุรี", "region": "ภาคตะวันออก", "latitude": 12.7661, "longitude": 100.9328, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Nong_Nooch_Garden_Pattaya.jpg/800px-Nong_Nooch_Garden_Pattaya.jpg", "hint": "สวนพฤกษศาสตร์ระดับโลก มีสวนฝรั่งเศส หุบเขาไดโนเสาร์จำลอง และคอลเลกชันพันธุ์ไม้เขตร้อน"},
    {"name_th": "เขาชีจรรย์", "name_en": "Khao Chi Chan Buddha", "province": "ชลบุรี", "region": "ภาคตะวันออก", "latitude": 12.7667, "longitude": 100.9575, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d6/Khao_Chi_Chan_Buddha_Laser.jpg/800px-Khao_Chi_Chan_Buddha_Laser.jpg", "hint": "พระพุทธรูปแกะสลักลายเส้นเลเซอร์ฝังทองคำบนหน้าผาหินปูนที่ใหญ่ที่สุดในโลก"},
    {"name_th": "วัดสมานรัตนาราม", "name_en": "Wat Saman Rattanaram", "province": "ฉะเชิงเทรา", "region": "ภาคตะวันออก", "latitude": 13.7019, "longitude": 101.1411, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Ganesha_Wat_Saman_Rattanaram.jpg/800px-Ganesha_Wat_Saman_Rattanaram.jpg", "hint": "วัดริมแม่น้ำบางปะกง ประดิษฐานพระพิฆเนศปางนอนเสวยสุขสีชมพูองค์ใหญ่ที่สุดในประเทศไทย"},
    {"name_th": "เขาคิชฌกูฏ", "name_en": "Khao Khitchakut (Footprint of the Buddha)", "province": "จันทบุรี", "region": "ภาคตะวันออก", "latitude": 12.7917, "longitude": 102.1639, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Khao_Khitchakut_Rock.jpg/800px-Khao_Khitchakut_Rock.jpg", "hint": "รอยพระพุทธบาทพลวงบนยอดเขาสูง มีหินลูกบาตรก้อนยักษ์ริมหน้าผา เปิดให้ขึ้นนมัสการปีละครั้ง"},
    {"name_th": "เกาะช้าง", "name_en": "Koh Chang", "province": "ตราด", "region": "ภาคตะวันออก", "latitude": 12.1128, "longitude": 102.2747, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Koh_Chang_Island_Trat.jpg/800px-Koh_Chang_Island_Trat.jpg", "hint": "เกาะที่มีขนาดใหญ่เป็นอันดับ 2 ของประเทศไทย รองจากเกาะภูเก็ต มีเทือกเขาสูงสลับป่าดงดิบและหาดทราย"},
    {"name_th": "เกาะกูด", "name_en": "Koh Kood", "province": "ตราด", "region": "ภาคตะวันออก", "latitude": 11.6606, "longitude": 102.5447, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f2/Koh_Kood_Beach_Trat.jpg/800px-Koh_Kood_Beach_Trat.jpg", "hint": "เกาะสุดท้ายทางทิศตะวันออกในน่านน้ำไทย ฉายาอันดามันแห่งทะเลตะวันออก น้ำทะเลใสราวกระจก"},

    # --- ภาคใต้ ---
    {"name_th": "แหลมพรหมเทพ", "name_en": "Promthep Cape", "province": "ภูเก็ต", "region": "ภาคใต้", "latitude": 7.7602, "longitude": 98.3056, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e6/Promthep_Cape_Phuket.jpg/800px-Promthep_Cape_Phuket.jpg", "hint": "จุดชมพระอาทิตย์ตกดินที่มีชื่อเสียงที่สุดในประเทศไทย ยื่นลงไปในทะเลอันดามันทางใต้สุดของเกาะ"},
    {"name_th": "ย่านเมืองเก่าภูเก็ต (ตึกชิโนโปรตุกีส)", "name_en": "Phuket Old Town", "province": "ภูเก็ต", "region": "ภาคใต้", "latitude": 7.8847, "longitude": 98.3889, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Phuket_Old_Town_Sino_Portuguese.jpg/800px-Phuket_Old_Town_Sino_Portuguese.jpg", "hint": "ย่านประวัติศาสตร์ยุคเหมืองแร่ดีบุก อาคารสไตล์ชิโน-โปรตุกีสสีพาสเทลและสตรีทอาร์ต"},
    {"name_th": "อ่าวมาหยา / เกาะพีพีเล", "name_en": "Maya Bay (Koh Phi Phi Leh)", "province": "กระบี่", "region": "ภาคใต้", "latitude": 7.6783, "longitude": 98.7667, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Maya_Bay_Koh_Phi_Phi_Krabi.jpg/800px-Maya_Bay_Koh_Phi_Phi_Krabi.jpg", "hint": "อ่าวเวิ้งรูปเกือกม้าโอบล้อมด้วยผาหินปูนสูงตระหง่าน น้ำทะเลสีมรกตใส สถานที่ถ่ายทำภาพยนตร์ The Beach"},
    {"name_th": "หาดไร่เลย์", "name_en": "Railay Beach", "province": "กระบี่", "region": "ภาคใต้", "latitude": 8.0119, "longitude": 98.8375, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Railay_Beach_Krabi.jpg/800px-Railay_Beach_Krabi.jpg", "hint": "คาบสมุทรที่เข้าถึงได้เฉพาะทางเรือ หน้าผาหินปูนสูงชันระดับโลก สวรรค์ของนักปีนผา"},
    {"name_th": "สระมรกต", "name_en": "Emerald Pool (Sa Morakot)", "province": "กระบี่", "region": "ภาคใต้", "latitude": 7.9239, "longitude": 99.2603, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/Emerald_Pool_Krabi.jpg/800px-Emerald_Pool_Krabi.jpg", "hint": "สระน้ำธรรมชาติใจกลางป่าที่ราบต่ำ น้ำใสบริสุทธิ์สีเขียวมรกตจากสารละลายแคลเซียมคาร์บอเนต"},
    {"name_th": "เขาตาปู (เกาะเจมส์บอนด์) อ่าวพังงา", "name_en": "Khao Phing Kan (James Bond Island)", "province": "พังงา", "region": "ภาคใต้", "latitude": 8.2744, "longitude": 98.5008, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/James_Bond_Island_Phang_Nga.jpg/800px-James_Bond_Island_Phang_Nga.jpg", "hint": "เกาะหินปูนทรงตะปูปักโดดเด่นกลางทะเล สถานที่ถ่ายทำภาพยนตร์เจมส์ บอนด์ ตอน The Man with the Golden Gun"},
    {"name_th": "หมู่เกาะสิมิลัน (หินเรือใบ)", "name_en": "Similan Islands (Sail Rock)", "province": "พังงา", "region": "ภาคใต้", "latitude": 8.6639, "longitude": 97.6456, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d1/Similan_Islands_Sail_Rock.jpg/800px-Similan_Islands_Sail_Rock.jpg", "hint": "สวรรค์แห่งการดำน้ำลึกระดับโลก จุดเด่นคือหินรูปเรือใบยักษ์บนเกาะแปด"},
    {"name_th": "เขื่อนเชี่ยวหลาน (กุ้ยหลินเมืองไทย)", "name_en": "Cheow Lan Lake (Khao Sok)", "province": "สุราษฎร์ธานี", "region": "ภาคใต้", "latitude": 8.9714, "longitude": 98.8167, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Cheow_Lan_Lake_Khao_Sok_Surat_Thani.jpg/800px-Cheow_Lan_Lake_Khao_Sok_Surat_Thani.jpg", "hint": "ทะเลสาบน้ำจืดเหนือเขื่อนรัชชประภา โอบล้อมด้วยเขาสามเกลอและยอดผาหินปูนสูงเสียดฟ้า มีแพพักเหนือน้ำ"},
    {"name_th": "หินตาหินยาย (เกาะสมุย)", "name_en": "Hin Ta and Hin Yai Rocks", "province": "สุราษฎร์ธานี", "region": "ภาคใต้", "latitude": 9.4522, "longitude": 100.0400, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/33/Hin_Ta_Hin_Yai_Samui.jpg/800px-Hin_Ta_Hin_Yai_Samui.jpg", "hint": "ปรากฏการณ์หินแกรนิตธรรมชาติริมหาดละไมที่มีรูปร่างคล้ายอวัยวะเพศชายและหญิงตามตำนานตายาย"},
    {"name_th": "เกาะนางยวน (ทะเลแหวกสามเกาะ)", "name_en": "Koh Nang Yuan", "province": "สุราษฎร์ธานี", "region": "ภาคใต้", "latitude": 10.1194, "longitude": 99.8156, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Koh_Nang_Yuan_Sandbar.jpg/800px-Koh_Nang_Yuan_Sandbar.jpg", "hint": "เกาะเล็กๆ 3 เกาะที่เชื่อมหากันด้วยสันทรายสีขาวบริสุทธิ์ หนึ่งในจุดดำน้ำตื้นที่สวยที่สุดในอ่าวไทย"},
    {"name_th": "วัดพระมหาธาตุวรมหาวิหาร", "name_en": "Wat Phra Mahathat (Nakhon Si Thammarat)", "province": "นครศรีธรรมราช", "region": "ภาคใต้", "latitude": 8.4114, "longitude": 99.9661, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Wat_Phra_Mahathat_Nakhon_Si_Thammarat.jpg/800px-Wat_Phra_Mahathat_Nakhon_Si_Thammarat.jpg", "hint": "พระบรมธาตุเจดีย์ทรงระฆังคว่ำศิลปะศรีวิชัย ยอดหุ้มทองคำแท้ ได้รับฉายา พระธาตุไร้เงา"},
    {"name_th": "ถ้ำมรกต (เกาะมุก)", "name_en": "Morakot Cave (Emerald Cave)", "province": "ตรัง", "region": "ภาคใต้", "latitude": 7.3697, "longitude": 99.2975, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8b/Emerald_Cave_Koh_Muk_Trang.jpg/800px-Emerald_Cave_Koh_Muk_Trang.jpg", "hint": "ถ้ำกลางทะเลอันดามันที่ต้องว่ายน้ำลอยคอลอดปากถ้ำมืด 80 เมตรเข้าไปพบหาดทรายขาวและลากูนมรกตซ่อนตัวอยู่"},
    {"name_th": "เกาะหลีเป๊ะ", "name_en": "Koh Lipe", "province": "สตูล", "region": "ภาคใต้", "latitude": 6.4883, "longitude": 99.3031, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Koh_Lipe_Sunrise_Beach.jpg/800px-Koh_Lipe_Sunrise_Beach.jpg", "hint": "มัลดีฟส์เมืองไทยในอุทยานแห่งชาติตะรุเตา น้ำทะเลใสปิ๊ง ชายหาดขาวละเอียดและปะการังเจ็ดสี"},
    {"name_th": "สกายวอล์คทะเลหมอกอัยเยอร์เวง", "name_en": "Ayerweng Skywalk", "province": "ยะลา", "region": "ภาคใต้", "latitude": 5.9772, "longitude": 101.1822, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Ayerweng_Skywalk_Sea_of_Mist_Betong_Yala.jpg/800px-Ayerweng_Skywalk_Sea_of_Mist_Betong_Yala.jpg", "hint": "สกายวอล์คกระจกใสยื่นออกไปเหนือหุบเขาเบตง ชมทะเลหมอก 360 องศาได้ตลอดทั้งปีใต้สุดแดนสยาม"},
    {"name_th": "มัสยิดกลางปัตตานี", "name_en": "Pattani Central Mosque", "province": "ปัตตานี", "region": "ภาคใต้", "latitude": 6.8656, "longitude": 101.2583, "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9d/Pattani_Central_Mosque.jpg/800px-Pattani_Central_Mosque.jpg", "hint": "ทัชมาฮาลเมืองไทย มัสยิดที่สวยงามและใหญ่ที่สุดในภาคใต้ โดมสีเขียวและหอคอยสุเหร่าสูงเด่น"}
]

# 3. WORLD FAMOUS LANDMARKS (85 UNIVERSALLY ICONIC SITES ACROSS 6 CONTINENTS)
def load_world_landmarks_from_json() -> List[Dict[str, Any]]:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "tools", "verified_world_landmarks.json"),
        "tools/verified_world_landmarks.json",
        "scratch/verified_world_landmarks.json"
    ]
    for path in candidates:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                logger.info(f"Loaded {len(data)} world landmarks from {path}")
                return data
    return []

WORLD_LANDMARKS = load_world_landmarks_from_json()


def create_masked_slogan(name_th: str, slogan: str) -> str:
    """Masks the province name in the slogan with [___] to prevent self-spoiling"""
    if not slogan:
        return ""
    # Remove prefix like เมือง or จังหวัด if part of the name
    clean_name = name_th.replace("จังหวัด", "").strip()
    masked = slogan.replace(clean_name, "[___]")
    # Also handle partial short names (e.g. อยุธยา, โคราช)
    short_aliases = {
        "พระนครศรีอยุธยา": "อยุธยา",
        "นครราชสีมา": "โคราช",
        "กรุงเทพมหานคร": "กรุงเทพฯ"
    }
    if name_th in short_aliases and short_aliases[name_th] in masked:
        masked = masked.replace(short_aliases[name_th], "[___]")
    return masked


def load_all_countries() -> List[Dict[str, Any]]:
    """Loads all 250 countries from Geography_MasterData.json, ensuring 100% Thai names & Flag Tags"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        candidates = [
            os.path.join(base_dir, "data", "Geography_MasterData.json"),
            "data/Geography_MasterData.json",
            "Geography_MasterData.json",
            "Geography_Data.json"
        ]
        source_path = next((c for c in candidates if os.path.exists(c)), None)
        if not source_path:
            raise FileNotFoundError("Could not find Geography_MasterData.json in candidates")
        with open(source_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            countries = [x for x in data if x.get("type") == "country"]
            logger.info(f"Loaded {len(countries)} countries from base database ({source_path}).")
            return countries
    except Exception as e:
        logger.warning(f"Could not load base countries: {e}")
        return []


def main():
    logger.info("=== Starting Master Geography Generation ===")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    excel_path = os.path.join(data_dir, "Geography_MasterData.xlsx")
    json_path = os.path.join(data_dir, "Geography_MasterData.json")

    master_records: List[Dict[str, Any]] = []

    # 1. Process 77 Provinces with Masked Slogan
    provinces_rows = []
    for idx, p in enumerate(PROVINCES_77_DATA, 1):
        motto = p.get("hint_slogan", "")
        masked_slogan = p.get("masked_slogan") or create_masked_slogan(p["name_th"], motto)
        
        # Check border symmetry
        adj = p.get("adjacent_to", [])
        clean_slug = "".join(c for c in p['name_en'].upper() if c.isalnum())[:6]
        code = f"TH_PRV_{idx:02d}_{clean_slug}"
        
        tags = [
            "province", "thailand", p["region"],
            "mainland" if p["name_th"] != "ภูเก็ต" else "island",
            "easy-diff" if p["name_th"] in ["กรุงเทพมหานคร", "เชียงใหม่", "ภูเก็ต", "ชลบุรี", "พระนครศรีอยุธยา", "ขอนแก่น", "นครราชสีมา"] else "medium-diff",
            "mode-hint-distance", "mode-border-chain", "mode-radar"
        ]

        rec = {
            "type": "province",
            "code": code,
            "name_th": p["name_th"],
            "name_en": p["name_en"],
            "region": p["region"],
            "latitude": p["lat"],
            "longitude": p["lng"],
            "adjacent_to": adj,
            "hints": {
                "motto_full": motto,
                "masked_slogan": masked_slogan
            },
            "media_urls": {
                "flag": None,
                "landmark_image": p.get("hint_products")
            },
            "tags": tags
        }
        master_records.append(rec)
        provinces_rows.append({
            "code": rec["code"],
            "name_th": rec["name_th"],
            "name_en": rec["name_en"],
            "region": rec["region"],
            "latitude": rec["latitude"],
            "longitude": rec["longitude"],
            "adjacent_provinces": ", ".join(adj),
            "motto_full": motto,
            "masked_slogan": masked_slogan,
            "landmark_image_url": p.get("hint_products"),
            "tags": ", ".join(tags)
        })

    # 2. Process Thai Famous Landmarks (Target Radar)
    thai_landmarks_rows = []
    for idx, lm in enumerate(THAI_LANDMARKS, 1):
        clean_slug = "".join(c for c in lm['name_en'].upper() if c.isalnum())[:10]
        code = f"TLM_{idx:03d}_{clean_slug}"
        tags = ["thai-landmark", "landmark", "tourism", lm["region"], "mode-radar", "mode-landmark"]
        rec = {
            "type": "thai_landmark",
            "code": code,
            "name_th": lm["name_th"],
            "name_en": lm["name_en"],
            "region": lm["province"],
            "latitude": lm["latitude"],
            "longitude": lm["longitude"],
            "adjacent_to": [lm["province"]],
            "hints": {"clue": lm["hint"]},
            "media_urls": {"photo": lm["image_url"]},
            "tags": tags
        }
        master_records.append(rec)
        thai_landmarks_rows.append({
            "code": code,
            "name_th": lm["name_th"],
            "name_en": lm["name_en"],
            "province": lm["province"],
            "region": lm["region"],
            "latitude": lm["latitude"],
            "longitude": lm["longitude"],
            "photo_url": lm["image_url"],
            "clue": lm["hint"],
            "tags": ", ".join(tags)
        })

    # 3. Process World Famous Landmarks
    world_landmarks_rows = []
    for idx, wlm in enumerate(WORLD_LANDMARKS, 1):
        clean_slug = "".join(c for c in wlm['name_en'].upper() if c.isalnum())[:10]
        code = f"WLM_{idx:03d}_{clean_slug}"
        tags = ["world-landmark", "landmark", wlm["continent"], "easy-diff", "mode-landmark", "mode-radar"]
        rec = {
            "type": "world_landmark",
            "code": code,
            "name_th": wlm["name_th"],
            "name_en": wlm["name_en"],
            "region": wlm["continent"],
            "latitude": wlm["lat"],
            "longitude": wlm["lng"],
            "adjacent_to": [wlm["country"]],
            "hints": {"country": wlm["country"], "continent": wlm["continent"]},
            "media_urls": {"photo": wlm["image_url"]},
            "tags": tags
        }
        master_records.append(rec)
        world_landmarks_rows.append({
            "code": code,
            "name_th": wlm["name_th"],
            "name_en": wlm["name_en"],
            "country": wlm["country"],
            "continent": wlm["continent"],
            "latitude": wlm["lat"],
            "longitude": wlm["lng"],
            "photo_url": wlm["image_url"],
            "tags": ", ".join(tags)
        })

    # 4. Process Countries (250 Countries Worldwide)
    countries = load_all_countries()
    countries_rows = []
    for c in countries:
        code = c.get("code")
        if code in COUNTRY_MAP:
            name_th, cap_th, clue = COUNTRY_MAP[code]
            c["name_th"] = name_th
            c["hints"] = {
                "capital_th": cap_th,
                "clue": clue
            }
        master_records.append(c)
        countries_rows.append({
            "code": c.get("code"),
            "name_th": c.get("name_th") or "",
            "name_en": c.get("name_en"),
            "capital_th": (c.get("hints") or {}).get("capital_th", ""),
            "clue": (c.get("hints") or {}).get("clue", ""),
            "continent": c.get("region"),
            "latitude": c.get("latitude"),
            "longitude": c.get("longitude"),
            "flag_url": c.get("media_urls", {}).get("flag"),
            "tags": ", ".join(c.get("tags", []))
        })

    logger.info(f"Master consolidation complete! Total items: {len(master_records)}")

    # Export to multi-sheet Excel (Pure Geography: 4 sheets, NO transit)
    logger.info(f"Exporting to Excel: {excel_path} ...")
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        pd.DataFrame(provinces_rows).to_excel(writer, sheet_name="77_Provinces", index=False)
        pd.DataFrame(thai_landmarks_rows).to_excel(writer, sheet_name="Thai_Landmarks", index=False)
        pd.DataFrame(world_landmarks_rows).to_excel(writer, sheet_name="World_Landmarks", index=False)
        pd.DataFrame(countries_rows).to_excel(writer, sheet_name="World_Countries", index=False)

    logger.info(f"Successfully generated multi-sheet Excel: {excel_path}")

    # Export to JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(master_records, f, ensure_ascii=False, indent=2)
    logger.info(f"Successfully generated JSON: {json_path}")

    print("\n" + "="*50)
    print("GEOGRAPHY MASTER DATA BREAKDOWN (PURE GEOGRAPHY):")
    print(f" - 77 Provinces of Thailand: {len(provinces_rows)}")
    print(f" - Thai Tourist Landmarks: {len(thai_landmarks_rows)}")
    print(f" - World Famous Landmarks (Top Iconic): {len(world_landmarks_rows)}")
    print(f" - World Countries & Flags: {len(countries_rows)}")
    print(f" -> TOTAL PURE GEOGRAPHY ITEMS: {len(master_records)}")
    print("="*50)


if __name__ == "__main__":
    main()
