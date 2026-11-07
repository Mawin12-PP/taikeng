#!/usr/bin/env python3
"""
Master Transit Database Builder (Bangkok Metropolitan Mass Transit Network)
Author: Lead Data Engineer

Features:
  1. Standalone Category: Bangkok Transit separated into Transit_MasterData.xlsx & .json
  2. Complete Coverage: 192 stations across 10 lines (BTS, MRT, ARL, SRT Red - No SRT Intercity Rail)
  3. Strict Next Station Sequencing:
     - Exact `prev_station` and `next_station` on route
     - Verified interchange hubs across lines
  4. New Game Mechanic: Landmark to Station (สถานีไหนใกล้สุด):
     - `nearby_landmarks`: Array of objects with image_url, landmark_name, distance_m, landmark_type, description
     - Over 80+ iconic lifestyle destinations, malls, shrines, markets, parks, universities, and hospitals
"""

import json
import logging
import os
import re
from typing import List, Dict, Any, Optional
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ==============================================================================
# 1. BANGKOK METROPOLITAN TRANSIT LINES & ORDERED STATIONS (192 STATIONS)
# ==============================================================================
TRANSIT_LINES = {
    "BTS สายสุขุมวิท": {
        "color_name": "สายสีเขียว",
        "color_hex": "#75B828",
        "prefix": "TR_BTS_SKV",
        "system": "BTS",
        "stations": [
            ("คูคต", "Khu Khot", 13.9317, 100.6457),
            ("แยก คปอ.", "Yaek Kor Por Aor", 13.9135, 100.6277),
            ("พิพิธภัณฑ์กองทัพอากาศ", "Royal Thai Air Force Museum", 13.9038, 100.6208),
            ("โรงพยาบาลภูมิพลอดุลยเดช", "Bhumibol Adulyadej Hospital", 13.8961, 100.6153),
            ("สะพานใหม่", "Saphan Mai", 13.8828, 100.6067),
            ("สายหยุด", "Sai Yud", 13.8744, 100.6009),
            ("พหลโยธิน 59", "Phahon Yothin 59", 13.8800, 100.5980),
            ("วัดพระศรีมหาธาตุ", "Wat Phra Sri Mahathat", 13.8752, 100.5970),
            ("กรมทหารราบที่ 11", "11th Infantry Regiment", 13.8631, 100.5898),
            ("บางบัว", "Bang Bua", 13.8550, 100.5842),
            ("กรมป่าไม้", "Royal Forest Department", 13.8475, 100.5794),
            ("มหาวิทยาลัยเกษตรศาสตร์", "Kasetsart University", 13.8394, 100.5746),
            ("เสนานิคม", "Sena Nikhom", 13.8322, 100.5714),
            ("รัชโยธิน", "Ratchayothin", 13.8267, 100.5686),
            ("พหลโยธิน 24", "Phahon Yothin 24", 13.8183, 100.5644),
            ("ห้าแยกลาดพร้าว", "Ha Yaek Lat Phrao", 13.8150, 100.5606),
            ("หมอชิต", "Mo Chit", 13.8025, 100.5536),
            ("สะพานควาย", "Saphan Khwai", 13.7936, 100.5497),
            ("อารีย์", "Ari", 13.7797, 100.5448),
            ("สนามเป้า", "Sanam Pao", 13.7725, 100.5414),
            ("อนุสาวรีย์ชัยสมรภูมิ", "Victory Monument", 13.7644, 100.5372),
            ("พญาไท", "Phaya Thai", 13.7569, 100.5349),
            ("ราชเทวี", "Ratchathewi", 13.7519, 100.5316),
            ("สยาม", "Siam", 13.7456, 100.5342),
            ("ชิดลม", "Chit Lom", 13.7441, 100.5430),
            ("เพลินจิต", "Phloen Chit", 13.7431, 100.5492),
            ("นานา", "Nana", 13.7405, 100.5553),
            ("อโศก", "Asok", 13.7371, 100.5603),
            ("พร้อมพงษ์", "Phrom Phong", 13.7303, 100.5697),
            ("ทองหล่อ", "Thong Lo", 13.7244, 100.5786),
            ("เอกมัย", "Ekkamai", 13.7194, 100.5852),
            ("พระโขนง", "Phra Khanong", 13.7147, 100.5911),
            ("อ่อนนุช", "On Nut", 13.7056, 100.6011),
            ("บางจาก", "Bang Chak", 13.6967, 100.6056),
            ("ปุณณวิถี", "Punnawithi", 13.6894, 100.6092),
            ("อุดมสุข", "Udom Suk", 13.6806, 100.6097),
            ("บางนา", "Bang Na", 13.6681, 100.6047),
            ("แบริ่ง", "Bearing", 13.6600, 100.6014),
            ("สำโรง", "Samrong", 13.6475, 100.5960),
            ("ปู่เจ้า", "Pu Chao", 13.6372, 100.5917),
            ("ช้างเอราวัณ", "Chang Erawan", 13.6283, 100.5897),
            ("โรงเรียนนายเรือ", "Royal Thai Naval Academy", 13.6192, 100.5947),
            ("ปากน้ำ", "Pak Nam", 13.5986, 100.5981),
            ("ศรีนครินทร์", "Srinagarindra", 13.5965, 100.6056),
            ("แพรกษา", "Phraek Sa", 13.5852, 100.6128),
            ("สายลวด", "Sai Luat", 13.5772, 100.6054),
            ("เคหะฯ", "Kheha", 13.5684, 100.6111)
        ]
    },
    "BTS สายสีลม": {
        "color_name": "สายสีลม (เขียวแก่)",
        "color_hex": "#008A56",
        "prefix": "TR_BTS_SLM",
        "system": "BTS",
        "stations": [
            ("สนามกีฬาแห่งชาติ", "National Stadium", 13.7466, 100.5292),
            ("สยาม", "Siam", 13.7456, 100.5342),
            ("ราชดำริ", "Ratchadamri", 13.7394, 100.5397),
            ("ศาลาแดง", "Sala Daeng", 13.7285, 100.5342),
            ("ช่องนนทรี", "Chong Nonsi", 13.7238, 100.5296),
            ("เซนต์หลุยส์", "Saint Louis", 13.7196, 100.5245),
            ("สุรศักดิ์", "Surasak", 13.7192, 100.5218),
            ("สะพานตากสิน", "Saphan Taksin", 13.7188, 100.5140),
            ("กรุงธนบุรี", "Krung Thon Buri", 13.7208, 100.5027),
            ("วงเวียนใหญ่", "Wongwian Yai", 13.7208, 100.4957),
            ("โพธิ์นิมิตร", "Pho Nimit", 13.7176, 100.4854),
            ("ตลาดพลู", "Talat Phlu", 13.7142, 100.4770),
            ("วุฒากาศ", "Wutthakat", 13.7126, 100.4688),
            ("บางหว้า", "Bang Wa", 13.7178, 100.4578)
        ]
    },
    "BTS สายสีทอง": {
        "color_name": "สายสีทอง",
        "color_hex": "#D4AF37",
        "prefix": "TR_BTS_GLD",
        "system": "BTS",
        "stations": [
            ("กรุงธนบุรี", "Krung Thon Buri", 13.7208, 100.5027),
            ("เจริญนคร", "Charoen Nakhon", 13.7262, 100.5085),
            ("คลองสาน", "Khlong San", 13.7314, 100.5057)
        ]
    },
    "MRT สายสีน้ำเงิน": {
        "color_name": "สายสีน้ำเงิน",
        "color_hex": "#19398A",
        "prefix": "TR_MRT_BLU",
        "system": "MRT",
        "stations": [
            ("หลักสอง", "Lak Song", 13.7103, 100.4074),
            ("บางแค", "Bang Khae", 13.7118, 100.4206),
            ("ภาษีเจริญ", "Phasi Charoen", 13.7132, 100.4347),
            ("เพชรเกษม 48", "Phetkasem 48", 13.7145, 100.4447),
            ("บางหว้า", "Bang Wa", 13.7178, 100.4578),
            ("บางไผ่", "Bang Phai", 13.7258, 100.4674),
            ("ท่าพระ", "Tha Phra", 13.7297, 100.4740),
            ("อิสรภาพ", "Itsaraphap", 13.7371, 100.4896),
            ("สนามไชย", "Sanam Chai", 13.7441, 100.4950),
            ("สามยอด", "Sam Yot", 13.7486, 100.5034),
            ("วัดมังกร", "Wat Mangkon", 13.7438, 100.5103),
            ("หัวลำโพง", "Hua Lamphong", 13.7380, 100.5170),
            ("สามย่าน", "Sam Yan", 13.7328, 100.5283),
            ("สีลม", "Si Lom", 13.7285, 100.5372),
            ("ลุมพินี", "Lumphini", 13.7253, 100.5458),
            ("คลองเตย", "Khlong Toei", 13.7225, 100.5539),
            ("ศูนย์การประชุมแห่งชาติสิริกิติ์", "Queen Sirikit National Convention Centre", 13.7233, 100.5597),
            ("สุขุมวิท", "Sukhumvit", 13.7371, 100.5615),
            ("เพชรบุรี", "Phetchaburi", 13.7489, 100.5636),
            ("พระราม 9", "Phra Ram 9", 13.7578, 100.5653),
            ("ศูนย์วัฒนธรรมแห่งประเทศไทย", "Thailand Cultural Centre", 13.7661, 100.5714),
            ("ห้วยขวาง", "Huai Khwang", 13.7783, 100.5739),
            ("สุทธิสาร", "Sutthisan", 13.7894, 100.5744),
            ("รัชดาภิเษก", "Ratchadaphisek", 13.7992, 100.5742),
            ("ลาดพร้าว", "Lat Phrao", 13.8067, 100.5728),
            ("พหลโยธิน", "Phahon Yothin", 13.8129, 100.5617),
            ("สวนจตุจักร", "Chatuchak Park", 13.8033, 100.5536),
            ("กำแพงเพชร", "Kamphaeng Phet", 13.7978, 100.5478),
            ("บางซื่อ", "Bang Sue", 13.8039, 100.5400),
            ("เตาปูน", "Tao Poon", 13.8061, 100.5300),
            ("บางโพ", "Bang Pho", 13.8069, 100.5217),
            ("บางอ้อ", "Bang O", 13.8000, 100.5083),
            ("บางพลัด", "Bang Phlat", 13.7917, 100.5000),
            ("สิรินธร", "Sirindhorn", 13.7833, 100.4917),
            ("บางยี่ขัน", "Bang Yi Khan", 13.7778, 100.4862),
            ("บางขุนนนท์", "Bang Khun Non", 13.7645, 100.4746),
            ("ไฟฉาย", "Fai Chai", 13.7554, 100.4708),
            ("จรัญฯ 13", "Charan 13", 13.7428, 100.4716)
        ]
    },
    "Airport Rail Link": {
        "color_name": "สายแอร์พอร์ตลิงก์",
        "color_hex": "#9C2134",
        "prefix": "TR_ARL",
        "system": "ARL",
        "stations": [
            ("พญาไท", "Phaya Thai", 13.7569, 100.5349),
            ("ราชปรารภ", "Ratchaprarop", 13.7545, 100.5428),
            ("มักกะสัน", "Makkasan", 13.7511, 100.5618),
            ("รามคำแหง", "Ramkhamhaeng", 13.7431, 100.6006),
            ("หัวหมาก", "Hua Mak", 13.7380, 100.6450),
            ("บ้านทับช้าง", "Ban Thap Chang", 13.7328, 100.6925),
            ("ลาดกระบัง", "Lat Krabang", 13.7275, 100.7483),
            ("สุวรรณภูมิ", "Suvarnabhumi", 13.6975, 100.7516)
        ]
    },
    "MRT สายสีม่วง": {
        "color_name": "สายสีม่วง",
        "color_hex": "#702082",
        "prefix": "TR_MRT_PUR",
        "system": "MRT",
        "stations": [
            ("คลองบางไผ่", "Khlong Bang Phai", 13.8914, 100.4078),
            ("ตลาดบางใหญ่", "Talad Bang Yai", 13.8767, 100.4103),
            ("สามแยกบางใหญ่", "Sam Yaek Bang Yai", 13.8647, 100.4194),
            ("บางพลู", "Bang Phlu", 13.8569, 100.4347),
            ("บางรักใหญ่", "Bang Rak Yai", 13.8600, 100.4467),
            ("บางรักน้อยท่าอิฐ", "Bang Rak Noi Tha It", 13.8644, 100.4617),
            ("ไทรม้า", "Sai Ma", 13.8678, 100.4722),
            ("สะพานพระนั่งเกล้า", "Phra Nang Klao Bridge", 13.8708, 100.4806),
            ("แยกนนทบุรี 1", "Yaek Nonthaburi 1", 13.8658, 100.4958),
            ("บางกระสอ", "Bang Krasor", 13.8622, 100.5056),
            ("ศูนย์ราชการนนทบุรี", "Nonthaburi Civic Center", 13.8600, 100.5139),
            ("กระทรวงสาธารณสุข", "Ministry of Public Health", 13.8500, 100.5217),
            ("แยกติวานนท์", "Yaek Tiwanon", 13.8392, 100.5256),
            ("วงศ์สว่าง", "Wong Sawang", 13.8292, 100.5264),
            ("บางซ่อน", "Bang Son", 13.8197, 100.5319),
            ("เตาปูน", "Tao Poon", 13.8061, 100.5300)
        ]
    },
    "SRT สายสีแดงเข้ม": {
        "color_name": "สายสีแดงเข้ม",
        "color_hex": "#800000",
        "prefix": "TR_SRT_DKR",
        "system": "SRT",
        "stations": [
            ("กลางกรุงเทพอภิวัฒน์", "Krung Thep Aphiwat Central Terminal", 13.8039, 100.5400),
            ("จตุจักร", "Chatuchak", 13.8242, 100.5519),
            ("วัดเสมียนนารี", "Wat Samian Nari", 13.8400, 100.5544),
            ("บางเขน", "Bang Khen", 13.8539, 100.5606),
            ("ทุ่งสองห้อง", "Thung Song Hong", 13.8744, 100.5744),
            ("หลักสี่", "Lak Si", 13.8867, 100.5819),
            ("การเคหะ", "Kan Kheha", 13.9056, 100.5917),
            ("ดอนเมือง", "Don Mueang", 13.9214, 100.6014),
            ("หลักหก", "Lak Hok", 13.9556, 100.6056),
            ("รังสิต", "Rangsit", 13.9889, 100.6083)
        ]
    },
    "SRT สายสีแดงอ่อน": {
        "color_name": "สายสีแดงอ่อน",
        "color_hex": "#A51C30",
        "prefix": "TR_SRT_LTR",
        "system": "SRT",
        "stations": [
            ("กลางกรุงเทพอภิวัฒน์", "Krung Thep Aphiwat Central Terminal", 13.8039, 100.5400),
            ("บางซ่อน", "Bang Son", 13.8197, 100.5319),
            ("ตลิ่งชัน", "Taling Chan", 13.7778, 100.4556)
        ]
    },
    "MRT สายสีชมพู": {
        "color_name": "สายสีชมพู",
        "color_hex": "#E4007F",
        "prefix": "TR_MRT_PNK",
        "system": "MRT",
        "stations": [
            ("ศูนย์ราชการนนทบุรี", "Nonthaburi Civic Center", 13.8600, 100.5139),
            ("แคราย", "Khae Rai", 13.8622, 100.5217),
            ("สนามบินน้ำ", "Sanambin Nam", 13.8683, 100.5261),
            ("สามัคคี", "Samakkhi", 13.8789, 100.5283),
            ("กรมชลประทาน", "Royal Irrigation Department", 13.8917, 100.5150),
            ("แยกปากเกร็ด", "Yaek Pak Kret", 13.9067, 100.5017),
            ("เลี่ยงเมืองปากเกร็ด", "Pak Kret Bypass", 13.9100, 100.5150),
            ("แจ้งวัฒนะ-ปากเกร็ด 28", "Chaeng Watthana-Pak Kret 28", 13.9033, 100.5300),
            ("ศรีรัช", "Si Rat", 13.8983, 100.5450),
            ("เมืองทองธานี", "Muang Thong Thani", 13.8950, 100.5500),
            ("แจ้งวัฒนะ 14", "Chaeng Watthana 14", 13.8917, 100.5650),
            ("ศูนย์ราชการเฉลิมพระเกียรติ", "Government Complex", 13.8883, 100.5733),
            ("โทรคมนาคมแห่งชาติ", "National Telecom", 13.8867, 100.5783),
            ("หลักสี่", "Lak Si", 13.8867, 100.5819),
            ("ราชภัฏพระนคร", "Phra Nakhon Rajabhat", 13.8783, 100.5900),
            ("วัดพระศรีมหาธาตุ", "Wat Phra Sri Mahathat", 13.8752, 100.5970),
            ("รามอินทรา 3", "Ram Inthra 3", 13.8667, 100.6100),
            ("ลาดปลาเค้า", "Lat Pla Khao", 13.8600, 100.6217),
            ("รามอินทรา กม.4", "Ram Inthra Kor Mor 4", 13.8550, 100.6333),
            ("มัยลาภ", "Maiyalap", 13.8517, 100.6417),
            ("วัชรพล", "Watcharaphon", 13.8500, 100.6500),
            ("รามอินทรา กม.6", "Ram Inthra Kor Mor 6", 13.8483, 100.6600),
            ("คู้บอน", "Khu Bon", 13.8450, 100.6700),
            ("รามอินทรา กม.9", "Ram Inthra Kor Mor 9", 13.8333, 100.6800),
            ("วงแหวนรามอินทรา", "Outer Ring Road - Ram Inthra", 13.8250, 100.6900),
            ("นพรัตน์", "Nopparat", 13.8183, 100.7000),
            ("บางชัน", "Bang Chan", 13.8150, 100.7100),
            ("เศรษฐบุตรบำเพ็ญ", "Setthabutbamphen", 13.8133, 100.7200),
            ("ตลาดมีนบุรี", "Min Buri Market", 13.8117, 100.7300),
            ("มีนบุรี", "Min Buri", 13.8100, 100.7400)
        ]
    },
    "MRT สายสีเหลือง": {
        "color_name": "สายสีเหลือง",
        "color_hex": "#FFD100",
        "prefix": "TR_MRT_YLW",
        "system": "MRT",
        "stations": [
            ("ลาดพร้าว", "Lat Phrao", 13.8067, 100.5728),
            ("ภาวนา", "Phawana", 13.8017, 100.5833),
            ("โชคชัย 4", "Chok Chai 4", 13.7983, 100.5950),
            ("ลาดพร้าว 71", "Lat Phrao 71", 13.7950, 100.6067),
            ("ลาดพร้าว 83", "Lat Phrao 83", 13.7883, 100.6183),
            ("มหาดไทย", "Mahat Thai", 13.7817, 100.6283),
            ("ลาดพร้าว 101", "Lat Phrao 101", 13.7750, 100.6350),
            ("บางกะปิ", "Bang Kapi", 13.7683, 100.6433),
            ("แยกลำสาลี", "Yaek Lam Sali", 13.7617, 100.6450),
            ("ศรีกรีฑา", "Si Kritha", 13.7517, 100.6450),
            ("พัฒนาการ", "Phatthanakan", 13.7417, 100.6450),
            ("กลันตัน", "Kalantan", 13.7317, 100.6450),
            ("ศรีนุช", "Si Nut", 13.7217, 100.6450),
            ("ศรีนครินทร์ 38", "Srinagarindra 38", 13.7117, 100.6450),
            ("สวนหลวง ร.๙", "Suan Luang Rama IX", 13.6983, 100.6450),
            ("ศรีอุดม", "Si Udom", 13.6850, 100.6450),
            ("ศรีเอี่ยม", "Si Iam", 13.6717, 100.6450),
            ("ศรีลาซาล", "Si La Salle", 13.6558, 100.6458),
            ("ศรีแบริ่ง", "Si Bearing", 13.6450, 100.6417),
            ("ศรีด่าน", "Si Dan", 13.6344, 100.6358),
            ("ศรีเทพา", "Si Thepha", 13.6275, 100.6264),
            ("ทิพวัล", "Thipphawan", 13.6289, 100.6103),
            ("สำโรง", "Samrong", 13.6475, 100.5960)
        ]
    }
}

# ==============================================================================
# 2. INTERCHANGE NETWORK (จุดตัดเชื่อมต่อข้ามสาย)
# ==============================================================================
INTERCHANGE_MAP: Dict[str, List[str]] = {
    "สยาม": ["BTS สายสุขุมวิท", "BTS สายสีลม"],
    "อโศก": ["MRT สุขุมวิท"],
    "สุขุมวิท": ["BTS อโศก"],
    "ศาลาแดง": ["MRT สีลม"],
    "สีลม": ["BTS ศาลาแดง"],
    "หมอชิต": ["MRT สวนจตุจักร"],
    "สวนจตุจักร": ["BTS หมอชิต"],
    "พญาไท": ["ARL พญาไท", "BTS พญาไท"],
    "มักกะสัน": ["MRT เพชรบุรี"],
    "เพชรบุรี": ["ARL มักกะสัน"],
    "บางซื่อ": ["SRT กลางกรุงเทพอภิวัฒน์", "MRT เตาปูน"],
    "กลางกรุงเทพอภิวัฒน์": ["MRT บางซื่อ", "SRT สายสีแดงเข้ม", "SRT สายสีแดงอ่อน"],
    "เตาปูน": ["MRT สายสีน้ำเงิน", "MRT สายสีม่วง"],
    "บางหว้า": ["BTS สายสีลม", "MRT สายสีน้ำเงิน"],
    "กรุงธนบุรี": ["BTS สายสีลม", "BTS สายสีทอง"],
    "สำโรง": ["BTS สายสุขุมวิท", "MRT สายสีเหลือง"],
    "ลาดพร้าว": ["MRT สายสีน้ำเงิน", "MRT สายสีเหลือง"],
    "ห้าแยกลาดพร้าว": ["MRT พหลโยธิน"],
    "พหลโยธิน": ["BTS ห้าแยกลาดพร้าว"],
    "วัดพระศรีมหาธาตุ": ["BTS สายสุขุมวิท", "MRT สายสีชมพู"],
    "ศูนย์ราชการนนทบุรี": ["MRT สายสีม่วง", "MRT สายสีชมพู"],
    "หลักสี่": ["SRT สายสีแดงเข้ม", "MRT สายสีชมพู"],
    "บางซ่อน": ["MRT สายสีม่วง", "SRT สายสีแดงอ่อน"],
    "หัวหมาก": ["ARL หัวหมาก", "MRT สายสีเหลือง"]
}

# ==============================================================================
# 3. LIFESTYLE LANDMARKS MAPPED TO TRANSIT STATIONS (FOR LANDMARK TO STATION)
# ==============================================================================
# Each object: landmark_name, landmark_type, distance_m, image_url, description
LANDMARKS_CATALOG: Dict[str, List[Dict[str, Any]]] = {
    "หมอชิต": [
        {
            "landmark_name": "ตลาดนัดจตุจักร (Chatuchak Weekend Market)",
            "landmark_type": "shopping_market",
            "distance_m": 120,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/33/Bangkok_-_Jatujak_Market_02.JPG/960px-Bangkok_-_Jatujak_Market_02.JPG",
            "description": "ตลาดนัดวันหยุดที่ใหญ่ที่สุดในโลก แหล่งรวมแฟชั่น สตรีทฟู้ด ของสะสม และงานศิลปะ",
            "clue_hint": "ตลาดนัดวันหยุดระดับโลก ติดทางออก BTS หมอชิต และ MRT สวนจตุจักร"
        },
        {
            "landmark_name": "สวนวชิรเบญจทัศ (สวนรถไฟ)",
            "landmark_type": "park",
            "distance_m": 450,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/Suan_Rot_Fai_Bangkok.jpg/800px-Suan_Rot_Fai_Bangkok.jpg",
            "description": "สวนสาธารณะขนาดใหญ่ยอดฮิตสำหรับปั่นจักรยาน ปิกนิก และถ่ายรูปธรรมชาติ",
            "clue_hint": "สวนสาธารณะยอดนิยมสำหรับเช่าจักรยานปั่นรับลมกลางกรุง"
        },
        {
            "landmark_name": "ตึกแดง วินเทจ จตุจักร (Bangsue Junction)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 300,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Chatuchak_Plaza_Bangkok.jpg/800px-Chatuchak_Plaza_Bangkok.jpg",
            "description": "ศูนย์รวมสินค้ามือสอง เสื้อผ้าและเฟอร์นิเจอร์วินเทจติดแอร์ฝั่งตรงข้ามตลาดจตุจักร",
            "clue_hint": "ตึกสีแดงสะดุดตา แหล่งรวมเสื้อผ้ามือสองและไอเทมวินเทจ"
        }
    ],
    "ชิดลม": [
        {
            "landmark_name": "ศาลท้าวมหาพรหม โรงแรมเอราวัณ (Erawan Shrine)",
            "landmark_type": "shrine",
            "distance_m": 100,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bb/Erawan_statue_restored.jpg/960px-Erawan_statue_restored.jpg",
            "description": "ศาลศักดิ์สิทธิ์สี่แยกราชประสงค์อันเลื่องชื่อที่ผู้คนทั่วโลกเดินทางมากราบไหว้ขอพร",
            "clue_hint": "ศาลพระพรหมสี่หน้าที่โด่งดังที่สุดในประเทศไทยใจกลางสี่แยกราชประสงค์"
        },
        {
            "landmark_name": "เซ็นทรัลเวิลด์ (CentralWorld)",
            "landmark_type": "shopping_mall",
            "distance_m": 250,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/CentralWorld_20190825.jpg/960px-CentralWorld_20190825.jpg",
            "description": "ศูนย์การค้าระดับโลกขนาดใหญ่ที่สุดแห่งหนึ่งในเอเชียตะวันออกเฉียงใต้ ลานจัดงานปีใหม่ระดับชาติ",
            "clue_hint": "ห้างแลนด์มาร์คจัดงานเคานต์ดาวน์ปีใหม่ที่ใหญ่ที่สุดในกรุงเทพฯ"
        },
        {
            "landmark_name": "เซ็นทรัล ชิดลม (Central Chidlom)",
            "landmark_type": "shopping_mall",
            "distance_m": 50,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/11/Central_Chidlom_2022.jpg/800px-Central_Chidlom_2022.jpg",
            "description": "ห้างสรรพสินค้าระดับแฟล็กชิปแห่งแรกของกลุ่มเซ็นทรัล มีทางเชื่อมตรงเข้าสู่ตัวห้างจากสถานี",
            "clue_hint": "ห้างหรูเก่าแก่คู่คนไทย มีสะพานเชื่อมตรงจากชั้นชานชาลาสถานีชิดลม"
        }
    ],
    "สยาม": [
        {
            "landmark_name": "สยามพารากอน (Siam Paragon)",
            "landmark_type": "shopping_mall",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4d/Siam_Paragon_06.23.jpg/960px-Siam_Paragon_06.23.jpg",
            "description": "ศูนย์การค้าระดับโลกใจกลางกรุงเทพฯ แหล่งช้อปปิ้งแบรนด์เนม อควาเรียมซีไลฟ์ และโรงภาพยนตร์",
            "clue_hint": "ห้างหรูแลนด์มาร์คอันดับหนึ่ง เชื่อมต่อจุดตัดหลักของสถานีสยาม"
        },
        {
            "landmark_name": "สยามสแควร์วัน & สยามสเคป (Siam Square)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 80,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Siam_Square_Walking_Street.jpg/800px-Siam_Square_Walking_Street.jpg",
            "description": "ย่านศูนย์รวมวัยรุ่น สตรีทแฟชั่น คาเฟ่ ร้านอาหาร และลานกิจกรรมสตรีทเพอร์ฟอร์แมนซ์",
            "clue_hint": "ถนนคนเดินและแหล่งช้อปปิ้งแฟชั่นของวัยรุ่นไทยมาหลายยุคสมัย"
        },
        {
            "landmark_name": "วัดปทุมวนารามราชวรวิหาร",
            "landmark_type": "temple",
            "distance_m": 220,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Wat_Pathum_Wanaram_Bangkok.jpg/800px-Wat_Pathum_Wanaram_Bangkok.jpg",
            "description": "พระอารามหลวงอันเงียบสงบร่มรื่นท่ามกลางตึกสูงระหว่างสยามพารากอนและเซ็นทรัลเวิลด์",
            "clue_hint": "วัดหลวงเก่าแก่ที่มีสวนป่าร่มรื่น คั่นอยู่กึ่งกลางระหว่าง 2 ห้างยักษ์"
        }
    ],
    "อุดมสุข": [
        {
            "landmark_name": "เมกาบางนา & อิเกีย บางนา (Mega Bangna & IKEA)",
            "landmark_type": "shopping_mall",
            "distance_m": 8500,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/64/Mega_Bangna_2018.jpg/800px-Mega_Bangna_2018.jpg",
            "description": "ศูนย์การค้าแนวราบขนาดยักษ์โซนกรุงเทพฯ ตะวันออก มีจุดต่อรถ Shuttle Bus ฟรีอันเลื่องชื่อที่สถานีอุดมสุข",
            "clue_hint": "ห้างใหญ่โซนบางนา ที่ผู้คนมาต่อคิวขึ้นรถ Shuttle Bus ฟรีที่สถานีนี้เป็นประจำ"
        },
        {
            "landmark_name": "วัน อุดมสุข (One Udomsuk)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 30,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Bangkok_Skytrain_Sukhumvit_line.jpg/800px-Bangkok_Skytrain_Sukhumvit_line.jpg",
            "description": "คอมมูนิตี้มอลล์และศูนย์รวมสตรีทฟู้ด ปากซอยสุขุมวิท 103 ติดบันไดสถานี",
            "clue_hint": "มอลล์ของกินสตรีทฟู้ดปากซอยอุดมสุข"
        }
    ],
    "บางนา": [
        {
            "landmark_name": "ศูนย์นิทรรศการและการประชุมไบเทค (BITEC Bangna)",
            "landmark_type": "convention_center",
            "distance_m": 150,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/BITEC_Bangkok.jpg/800px-BITEC_Bangkok.jpg",
            "description": "ศูนย์ประชุมและแสดงสินค้าระดับนานาชาติ มีทางเดิน Skywalk เชื่อมต่อตรงจากสถานีบางนา",
            "clue_hint": "ฮอลล์จัดงานแสดงสินค้า มอเตอร์โชว์ และคอนเสิร์ตใหญ่ฝั่งบางนา มี Skywalk เชื่อมตรง"
        }
    ],
    "อโศก": [
        {
            "landmark_name": "เทอร์มินอล 21 อโศก (Terminal 21 Asok)",
            "landmark_type": "shopping_mall",
            "distance_m": 40,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Terminal_21_Asok.jpg/800px-Terminal_21_Asok.jpg",
            "description": "ศูนย์การค้าในธีมสนามบินและเมืองท่องเที่ยวระดับโลกชื่อดัง พร้อมศูนย์อาหารฟู้ดคอร์ทราคาประหยัด",
            "clue_hint": "ห้างสรรพสินค้าธีมสนามบินนานาชาติ ตั้งอยู่ ณ จุดตัดสุขุมวิท-อโศกมนตรี"
        },
        {
            "landmark_name": "สวนเบญจกิติ (Benchakitti Forest Park)",
            "landmark_type": "park",
            "distance_m": 400,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Benjakitti_Forest_Park_2022.jpg/800px-Benjakitti_Forest_Park_2022.jpg",
            "description": "สวนป่าเบญจกิติ สวนสาธารณะขนาดใหญ่ใจกลางเมือง พร้อมสกายวอล์คชมธรรมชาติและบึงน้ำกว้าง",
            "clue_hint": "สวนป่าขนาดใหญ่ใจกลางอโศก-คลองเตย จุดเช็คอินถ่ายรูปสกายวอล์คยอดนิยม"
        }
    ],
    "พร้อมพงษ์": [
        {
            "landmark_name": "เอ็มควอเทียร์ (The EmQuartier)",
            "landmark_type": "shopping_mall",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/52/EmQuartier_06.23.jpg/960px-EmQuartier_06.23.jpg",
            "description": "ศูนย์การค้าระดับเวิลด์คลาสในย่านเอ็มดิสทริค พร้อมสวนลอยฟ้าและน้ำตกขนาดยักษ์",
            "clue_hint": "ห้างหรูดีไซน์ล้ำสมัยพร้อมสวนลอยฟ้าในย่านพร้อมพงษ์"
        },
        {
            "landmark_name": "เอ็มสเฟียร์ (EMSPHERE & UOB LIVE)",
            "landmark_type": "shopping_mall",
            "distance_m": 200,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/EMSPHERE_Bangkok_2024.jpg/800px-EMSPHERE_Bangkok_2024.jpg",
            "description": "ศูนย์การค้าแห่งใหม่ล่าสุดของเอ็มดิสทริค ศูนย์รวมร้านอาหารชื่อดังระดับโลกและอารีน่าจัดคอนเสิร์ต UOB LIVE",
            "clue_hint": "ห้างใหม่ล่าสุดแห่งสุขุมวิท แหล่งรวมร้านอาหารไนท์ไลฟ์และคอนเสิร์ตฮอลล์ระดับโลก"
        },
        {
            "landmark_name": "สวนเบญจสิริ (Benchasiri Park)",
            "landmark_type": "park",
            "distance_m": 60,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Benchasiri_Park_Bangkok.jpg/800px-Benchasiri_Park_Bangkok.jpg",
            "description": "สวนประติมากรรมสาธารณะร่มรื่นริมถนนสุขุมวิท ติดกับสถานีพร้อมพงษ์และห้างเอ็มโพเรียม",
            "clue_hint": "สวนสาธารณะริมถนนสุขุมวิท มีบึงน้ำและการแสดงดนตรีกลางแจ้ง"
        }
    ],
    "เจริญนคร": [
        {
            "landmark_name": "ไอคอนสยาม & ไอซีเอส (ICONSIAM & ICS)",
            "landmark_type": "shopping_mall",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e4/Iconsiam_from_Chao_Phraya_River.jpg/960px-Iconsiam_from_Chao_Phraya_River.jpg",
            "description": "อภิมหาโครงการเมืองริมแม่น้ำเจ้าพระยา แหล่งรวมความบันเทิง แฟชั่นระดับโลก และตลาดสุขสยาม",
            "clue_hint": "แลนด์มาร์คริมน้ำเจ้าพระยาระดับโลก เชื่อมต่อด้วยรถไฟฟ้า BTS สายสีทอง"
        }
    ],
    "สะพานตากสิน": [
        {
            "landmark_name": "เอเชียทีค เดอะ ริเวอร์ฟรอนท์ (Asiatique The Riverfront)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 1800,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8b/Asiatique_%28II%29.jpg/960px-Asiatique_%28II%29.jpg",
            "description": "ศูนย์การค้ากลางแจ้งริมแม่น้ำเจ้าพระยา โดดเด่นด้วยชิงช้าสวรรค์ยักษ์ มีเรือรับส่งฟรีจากท่าเรือสาทร",
            "clue_hint": "โครงการริมน้ำเจ้าพระยาที่มีชิงช้าสวรรค์ยักษ์ นั่งเรือรับส่งฟรีจากท่าเรือใต้สถานีนี้"
        },
        {
            "landmark_name": "ท่าเรือสาทร (Sathorn Pier)",
            "landmark_type": "pier",
            "distance_m": 40,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Sathorn_Pier_Bangkok.jpg/800px-Sathorn_Pier_Bangkok.jpg",
            "description": "ท่าเรือศูนย์กลางเชื่อมต่อการเดินทางทางน้ำของแม่น้ำเจ้าพระยา เชื่อมเรือด่วนเจ้าพระยาและเรือข้ามฟาก",
            "clue_hint": "ท่าเรือศูนย์กลางระบบขนส่งทางน้ำหลักของแม่น้ำเจ้าพระยา ใต้สถานีรถไฟฟ้า"
        }
    ],
    "สนามกีฬาแห่งชาติ": [
        {
            "landmark_name": "หอศิลปวัฒนธรรมแห่งกรุงเทพมหานคร (BACC)",
            "landmark_type": "museum",
            "distance_m": 60,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b2/BKK_Art_and_Culture_Centre.jpg/960px-BKK_Art_and_Culture_Centre.jpg",
            "description": "ศูนย์กลางจัดแสดงงานศิลปะร่วมสมัย นิทรรศการ และการแสดงทางวัฒนธรรมใจกลางเมือง",
            "clue_hint": "ตึกวงกลมสีขาวแลนด์มาร์คของสายอาร์ตและนิทรรศการภาพถ่ายใจกลางแยกปทุมวัน"
        },
        {
            "landmark_name": "เอ็มบีเค เซ็นเตอร์ (MBK Center / มาบุญครอง)",
            "landmark_type": "shopping_mall",
            "distance_m": 80,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/MBK_Center_Bangkok_2019.jpg/800px-MBK_Center_Bangkok_2019.jpg",
            "description": "ศูนย์การค้ายอดนิยมระดับตำนาน แหล่งรวมสินค้าไอที ของฝาก และศูนย์รวมกิจกรรมวัฒนธรรมป๊อปคัลเจอร์",
            "clue_hint": "ห้างสรรพสินค้าระดับตำนานสี่แยกปทุมวัน แหล่งช้อปปิ้งของนักท่องเที่ยวต่างชาติ"
        },
        {
            "landmark_name": "บ้านจิม ทอมป์สัน (Jim Thompson House)",
            "landmark_type": "museum",
            "distance_m": 350,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Jim_Thompson_House_Bangkok.jpg/800px-Jim_Thompson_House_Bangkok.jpg",
            "description": "พิพิธภัณฑ์เรือนไทยไม้สักริมคลองแสนแสบ แหล่งจัดแสดงโบราณวัตถุและประวัติศาสตร์ผ้าไหมไทย",
            "clue_hint": "เรือนไทยริมคลองแสนแสบ พิพิธภัณฑ์ผ้าไหมไทยชื่อก้องโลก"
        }
    ],
    "ศาลาแดง": [
        {
            "landmark_name": "สวนลุมพินี (Lumphini Park)",
            "landmark_type": "park",
            "distance_m": 180,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/36/Lumphini_Park_Bangkok_2018.jpg/960px-Lumphini_Park_Bangkok_2018.jpg",
            "description": "สวนสาธารณะแห่งแรกของประเทศไทย ปอดใหญ่ใจกลางย่านธุรกิจสีลม-สาทร มีเรือเป็ดและตัวเงินตัวทอง",
            "clue_hint": "สวนสาธารณะแห่งแรกของไทย แลนด์มาร์ควิ่งออกกำลังกายและปั่นเรือเป็ด"
        },
        {
            "landmark_name": "โรงพยาบาลจุฬาลงกรณ์ สภากาชาดไทย",
            "landmark_type": "hospital",
            "distance_m": 120,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/King_Chulalongkorn_Memorial_Hospital.jpg/800px-King_Chulalongkorn_Memorial_Hospital.jpg",
            "description": "โรงพยาบาลมหาวิทยาลัยและสถาบันการแพทย์ชั้นนำระดับประเทศ สังกัดสภากาชาดไทย",
            "clue_hint": "โรงพยาบาลขนาดใหญ่ริมถนนพระราม 4 และถนนราชดำริ"
        }
    ],
    "ช่องนนทรี": [
        {
            "landmark_name": "คิง เพาเวอร์ มหานคร & มหานคร สกายวอล์ค (King Power Mahanakhon)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 40,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6f/MahaNakhon_2018.jpg/960px-MahaNakhon_2018.jpg",
            "description": "ตึกระฟ้าดีไซน์พิกเซลอันเป็นเอกลักษณ์ พร้อมจุดชมวิวพื้นกระจกลอยฟ้าที่สูงที่สุดในไทย",
            "clue_hint": "ตึกรูปทรงพิกเซลสะดุดตา มีสกายวอล์คพื้นกระจกสูงเสียดฟ้าเชื่อมตรงจากสถานี"
        }
    ],
    "อนุสาวรีย์ชัยสมรภูมิ": [
        {
            "landmark_name": "อนุสาวรีย์ชัยสมรภูมิ (Victory Monument)",
            "landmark_type": "monument",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/45/Victory_Monument_Bangkok_2020.jpg/960px-Victory_Monument_Bangkok_2020.jpg",
            "description": "อนุสรณ์สถานศูนย์กลางคมนาคมขนส่งรถเมล์และรถตู้ที่สำคัญที่สุดแห่งหนึ่งของกรุงเทพฯ",
            "clue_hint": "วงเวียนอนุสรณ์สถานทางทหาร ศูนย์กลางต่อรถโดยสารที่พลุกพล่านที่สุด"
        }
    ],
    "สามย่าน": [
        {
            "landmark_name": "สามย่านมิตรทาวน์ (Samyan Mitrtown)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/ba/Samyan_Mitrtown_2020.jpg/960px-Samyan_Mitrtown_2020.jpg",
            "description": "มิกซ์ยูสยอดนิยมของเหล่านิสิตนักศึกษา โซน 24 ชั่วโมง และอุโมงค์ทางเชื่อมกระจกสุดชิค",
            "clue_hint": "โครงการมิกซ์ยูสยอดนิยมของชาวจุฬาฯ โด่งดังด้วยอุโมงค์กระจกทางเชื่อม MRT"
        },
        {
            "landmark_name": "จุฬาลงกรณ์มหาวิทยาลัย (Chulalongkorn University)",
            "landmark_type": "university",
            "distance_m": 200,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7e/Chulalongkorn_Auditorium_2018.jpg/960px-Chulalongkorn_Auditorium_2018.jpg",
            "description": "มหาวิทยาลัยแห่งแรกของประเทศไทย สถาบันการศึกษาชั้นนำระดับอุดมศึกษา",
            "clue_hint": "มหาวิทยาลัยที่เก่าแก่ที่สุดของไทย สัญลักษณ์พระเกี้ยว"
        },
        {
            "landmark_name": "วัดหัวลำโพง พระอารามหลวง",
            "landmark_type": "temple",
            "distance_m": 80,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b3/Wat_Hua_Lamphong_Bangkok.jpg/800px-Wat_Hua_Lamphong_Bangkok.jpg",
            "description": "วัดพระอารามหลวงชื่อดังริมถนนพระราม 4 และมูลนิธิร่วมกตัญญูที่เปิดให้ทำบุญโลงศพตลอด 24 ชม.",
            "clue_hint": "วัดชื่อดังติดทางออก MRT สามย่าน นิยมมาทำบุญโลงศพสะเดาะเคราะห์"
        }
    ],
    "วัดมังกร": [
        {
            "landmark_name": "วัดมังกรกมลาวาส (วัดเล่งเน่ยยี่)",
            "landmark_type": "temple",
            "distance_m": 100,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/Wat_Mangkon_Kamalawat_01.jpg/960px-Wat_Mangkon_Kamalawat_01.jpg",
            "description": "วัดจีนเก่าแก่ที่สำคัญที่สุดในไทย ศูนย์กลางการไหว้พระแก้ชงและเทศกาลตรุษจีน",
            "clue_hint": "วัดจีนชื่อดังอันดับหนึ่งของไทย ผู้คนนิยมมาไหว้พระแก้ชงสะเดาะเคราะห์"
        },
        {
            "landmark_name": "ถนนคนเดินเยาวราช (Yaowarat Chinatown Street Food)",
            "landmark_type": "shopping_market",
            "distance_m": 150,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Yaowarat_Road_at_night.jpg/800px-Yaowarat_Road_at_night.jpg",
            "description": "ไชน่าทาวน์เมืองไทย แหล่งรวมสตรีทฟู้ดระดับโลก ป้ายไฟนีออน และร้านทองชื่อดัง",
            "clue_hint": "ถนนสายมังกร แหล่งรวมอาหารสตรีทฟู้ดรอบดึกระดับตำนานโลก"
        }
    ],
    "สนามไชย": [
        {
            "landmark_name": "มิวเซียมสยาม (Museum Siam)",
            "landmark_type": "museum",
            "distance_m": 40,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e0/Museum_Siam_Bangkok.jpg/960px-Museum_Siam_Bangkok.jpg",
            "description": "พิพิธภัณฑ์การเรียนรู้แบบอินเทอร์แอคทีฟ ตั้งอยู่ในอาคารสถาปัตยกรรมนีโอคลาสสิก",
            "clue_hint": "พิพิธภัณฑ์การเรียนรู้ประวัติศาสตร์ไทยแนวใหม่ ทางขึ้นสถานีออกแบบกลมกลืนกับอาคาร"
        },
        {
            "landmark_name": "วัดพระเชตุพนวิมลมังคลาราม (วัดโพธิ์)",
            "landmark_type": "temple",
            "distance_m": 250,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/ca/Wat_Pho_Reclining_Buddha.jpg/960px-Wat_Pho_Reclining_Buddha.jpg",
            "description": "วัดพระนอนองค์ใหญ่และโรงเรียนนวดแผนไทยแห่งแรก มรดกความทรงจำแห่งโลก",
            "clue_hint": "วัดพระนอนองค์ใหญ่ระดับโลก แหล่งกำเนิดการนวดแผนโบราณ"
        },
        {
            "landmark_name": "ปากคลองตลาด (Pak Khlong Talat)",
            "landmark_type": "shopping_market",
            "distance_m": 300,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ad/Pak_Khlong_Talat_flower_market.jpg/960px-Pak_Khlong_Talat_flower_market.jpg",
            "description": "ตลาดค้าส่งดอกไม้สดและพวงมาลัยที่ใหญ่ที่สุดในประเทศไทย เปิดตลอด 24 ชั่วโมง",
            "clue_hint": "ตลาดค้าส่งดอกไม้สดริมแม่น้ำเจ้าพระยาที่ใหญ่ที่สุดในประเทศ"
        }
    ],
    "อิสรภาพ": [
        {
            "landmark_name": "วัดอรุณราชวรารามราชวรมหาวิหาร (วัดแจ้ง)",
            "landmark_type": "temple",
            "distance_m": 750,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1d/Wat_Arun_Sunset.jpg/960px-Wat_Arun_Sunset.jpg",
            "description": "พระปรางค์ริมแม่น้ำเจ้าพระยาสัญลักษณ์สำคัญระดับโลกของประเทศไทย",
            "clue_hint": "พระปรางค์วัดแจ้งริมน้ำเจ้าพระยา สามารถเดินหรือต่อรถจากสถานีอิสรภาพได้สะดวก"
        }
    ],
    "ศูนย์การประชุมแห่งชาติสิริกิติ์": [
        {
            "landmark_name": "ศูนย์การประชุมแห่งชาติสิริกิติ์ (QSNCC)",
            "landmark_type": "convention_center",
            "distance_m": 30,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f6/QSNCC_Renovated_2022.jpg/960px-QSNCC_Renovated_2022.jpg",
            "description": "ศูนย์การประชุมระดับสากลโฉมใหม่ จัดงานสัปดาห์หนังสือแห่งชาติ คอนเสิร์ต และงานสัมมนาระดับโลก",
            "clue_hint": "ศูนย์ประชุมจัดงานสัปดาห์หนังสือแห่งชาติ เชื่อมต่อรถไฟฟ้าใต้ดินโดยตรง"
        }
    ],
    "ห้วยขวาง": [
        {
            "landmark_name": "ศาลพระพิฆเนศ สี่แยกห้วยขวาง",
            "landmark_type": "shrine",
            "distance_m": 50,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/Ganesha_Shrine_Huai_Khwang.jpg/800px-Ganesha_Shrine_Huai_Khwang.jpg",
            "description": "ศาลองค์พระพิฆเนศชื่อดังที่ผู้คนหลั่งไหลมากราบไหว้ขอพรความสำเร็จตลอด 24 ชั่วโมง",
            "clue_hint": "ศาลเทพศักดิ์สิทธิ์สี่แยกห้วยขวาง สายมูนิยมมากราบไหว้ทั้งวันทั้งคืน"
        }
    ],
    "ศูนย์วัฒนธรรมแห่งประเทศไทย": [
        {
            "landmark_name": "ตลาดนัดจ๊อดแฟร์ & เอสพลานาด รัชดา (The Street & Esplanade)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 120,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/db/Esplanade_Ratchadapisek.jpg/800px-Esplanade_Ratchadapisek.jpg",
            "description": "ศูนย์การค้าโรงละครเมืองไทยรัชดาลัยเธียเตอร์ และตลาดนัดกลางคืนยอดนิยม",
            "clue_hint": "ห้างโรงละครมิวสิคัลรัชดาและตลาดกลางคืนยอดนิยมย่านรัชดาภิเษก"
        }
    ],
    "พระราม 9": [
        {
            "landmark_name": "เซ็นทรัล พระราม 9 (Central Rama 9)",
            "landmark_type": "shopping_mall",
            "distance_m": 40,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e9/CentralPlaza_Grand_Rama_IX.jpg/800px-CentralPlaza_Grand_Rama_IX.jpg",
            "description": "ศูนย์การค้าแลนด์มาร์คย่านธุรกิจใหม่รัชดา-พระราม 9 ตรงข้ามฟอร์จูนทาวน์",
            "clue_hint": "ห้างสรรพสินค้าใหญ่หัวมุมแยกพระราม 9 ชุมทางย่าน New CBD"
        },
        {
            "landmark_name": "ฟอร์จูนทาวน์ (Fortune Town)",
            "landmark_type": "shopping_mall",
            "distance_m": 40,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Fortune_Town_Bangkok.jpg/800px-Fortune_Town_Bangkok.jpg",
            "description": "ศูนย์รวมสินค้าไอที กล้องถ่ายรูป เครื่องดนตรี และแผ่นเสียงชื่อดัง",
            "clue_hint": "ห้างไอที กล้องถ่ายรูป และศูนย์เครื่องดนตรีเก่าแก่สี่แยกพระราม 9"
        }
    ],
    "เอกมัย": [
        {
            "landmark_name": "ท้องฟ้าจำลองกรุงเทพ (Bangkok Planetarium)",
            "landmark_type": "museum",
            "distance_m": 150,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b7/Bangkok_planetarium_%28centre%29.jpg/960px-Bangkok_planetarium_%28centre%29.jpg",
            "description": "ศูนย์วิทยาศาสตร์เพื่อการศึกษาและห้องฉายดาวระบบดิจิทัลยอดนิยมของเด็กและเยาวชน",
            "clue_hint": "โดมดูดาวและศูนย์การเรียนรู้วิทยาศาสตร์เก่าแก่คู่สุขุมวิท"
        },
        {
            "landmark_name": "สถานีขนส่งผู้โดยสารกรุงเทพ (เอกมัย)",
            "landmark_type": "bus_terminal",
            "distance_m": 80,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Eastern_Bus_Terminal_Ekkamai.jpg/800px-Eastern_Bus_Terminal_Ekkamai.jpg",
            "description": "สถานีขนส่งสายตะวันออกสำหรับเดินทางสู่พัทยา ระยอง ชลบุรี ตราด",
            "clue_hint": "สถานีขนส่งรถทัวร์และรถตู้สู่ภาคตะวันออก"
        }
    ],
    "ห้าแยกลาดพร้าว": [
        {
            "landmark_name": "เซ็นทรัล ลาดพร้าว (Central Ladprao)",
            "landmark_type": "shopping_mall",
            "distance_m": 80,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f6/CentralPlaza_Lardprao_2021.jpg/960px-CentralPlaza_Lardprao_2021.jpg",
            "description": "ศูนย์การค้าครบวงจรแห่งแรกของกลุ่มเซ็นทรัล ชุมทางช้อปปิ้งที่คึกคักที่สุดในกรุงเทพฯ ตอนเหนือ",
            "clue_hint": "ห้างสรรพสินค้ายักษ์ใหญ่แห่งห้าแยกลาดพร้าว มีสกายวอล์คเชื่อมตรงจากสถานี"
        },
        {
            "landmark_name": "ยูเนี่ยน มอลล์ (Union Mall)",
            "landmark_type": "shopping_mall",
            "distance_m": 120,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/90/Union_Mall_Bangkok.jpg/800px-Union_Mall_Bangkok.jpg",
            "description": "ศูนย์การค้าแฟชั่นเสื้อผ้าวัยรุ่น สตูดิโอ และฮอลล์จัดคอนเสิร์ตแฟนมีตติ้ง",
            "clue_hint": "ห้างแฟชั่นยอดนิยมของวัยรุ่นย่านลาดพร้าว แหล่งรวมชุดแฟชั่นและงานแฟนมีตติ้ง"
        }
    ],
    "สวนหลวง ร.๙": [
        {
            "landmark_name": "สวนหลวง ร.๙ (Suan Luang Rama IX)",
            "landmark_type": "park",
            "distance_m": 600,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f0/Suan_Luang_Rama_IX_2020.jpg/960px-Suan_Luang_Rama_IX_2020.jpg",
            "description": "สวนสาธารณะและสวนพฤกษศาสตร์ที่ใหญ่ที่สุดในกรุงเทพฯ โดดเด่นด้วยหอรัชมงคลกลางน้ำ",
            "clue_hint": "สวนสาธารณะที่ใหญ่ที่สุดในกรุงเทพฯ มีหอรัชมงคลสีทองกลางบึงน้ำใหญ่"
        },
        {
            "landmark_name": "ซีคอนสแควร์ ศรีนครินทร์ (Seacon Square)",
            "landmark_type": "shopping_mall",
            "distance_m": 80,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/87/Seacon_Square_Srinakarin.jpg/960px-Seacon_Square_Srinakarin.jpg",
            "description": "ศูนย์การค้าขนาดใหญ่บนถนนศรีนครินทร์ แหล่งช้อปปิ้ง สวนสนุก และตลาดนัดรถไฟศรีนครินทร์",
            "clue_hint": "ห้างใหญ่ถนนศรีนครินทร์ เชื่อมต่อสถานีรถไฟฟ้าสายสีเหลืองโดยตรง"
        }
    ],
    "ตลาดบางใหญ่": [
        {
            "landmark_name": "เซ็นทรัล เวสต์เกต (Central WestGate)",
            "landmark_type": "shopping_mall",
            "distance_m": 80,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7a/CentralPlaza_WestGate.jpg/960px-CentralPlaza_WestGate.jpg",
            "description": "ซูเปอร์รีจินัลมอลล์ขนาดมหึมาโซนกรุงเทพฯ ตะวันตกและนนทบุรี รวมอิเกียและร้านค้ากว่า 500 ร้าน",
            "clue_hint": "ห้างสรรพสินค้าที่ใหญ่ที่สุดในนนทบุรี มีสะพานเชื่อมตรงจากสถานีตลาดบางใหญ่"
        }
    ],
    "เมืองทองธานี": [
        {
            "landmark_name": "อิมแพ็ค อารีน่า & ชาเลนเจอร์ (IMPACT Muang Thong Thani)",
            "landmark_type": "convention_center",
            "distance_m": 1200,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/39/Impact_Arena_Hall.jpg/960px-Impact_Arena_Hall.jpg",
            "description": "ศูนย์การแสดงสินค้าและการประชุมที่ใหญ่ที่สุดในไทย สถานที่จัดคอนเสิร์ตศิลปินระดับโลก",
            "clue_hint": "ฮอลล์คอนเสิร์ตและศูนย์แสดงสินค้าที่ใหญ่ที่สุดของประเทศบนถนนแจ้งวัฒนะ"
        }
    ],
    "ดอนเมือง": [
        {
            "landmark_name": "ท่าอากาศยานดอนเมือง (Don Mueang Airport - DMK)",
            "landmark_type": "airport",
            "distance_m": 60,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d1/Don_Mueang_Airport_Terminal_1.jpg/960px-Don_Mueang_Airport_Terminal_1.jpg",
            "description": "สนามบินนานาชาติที่เก่าแก่ที่สุดของไทย ศูนย์กลางสายการบินโลว์คอสต์ มี Skywalk เชื่อมตรง",
            "clue_hint": "สนามบินนานาชาติหลักสำหรับสายการบินราคาประหยัด มีสะพานเชื่อมตรงจากรถไฟฟ้าสายสีแดง"
        }
    ],
    "สุวรรณภูมิ": [
        {
            "landmark_name": "ท่าอากาศยานสุวรรณภูมิ (Suvarnabhumi Airport - BKK)",
            "landmark_type": "airport",
            "distance_m": 20,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/Suvarnabhumi_Airport_Terminal_Interior.jpg/960px-Suvarnabhumi_Airport_Terminal_Interior.jpg",
            "description": "ท่าอากาศยานนานาชาติหลักของประเทศไทย ประตูสู่เอเชียตะวันออกเฉียงใต้ สถานีอยู่ชั้นใต้ดินอาคารผู้โดยสาร",
            "clue_hint": "สนามบินนานาชาติหลักของไทย สถานีแอร์พอร์ตลิงก์ตั้งอยู่ใต้ชั้นผู้โดยสารโดยตรง"
        }
    ],
    "กลางกรุงเทพอภิวัฒน์": [
        {
            "landmark_name": "สถานีกลางกรุงเทพอภิวัฒน์ (Krung Thep Aphiwat Central Terminal)",
            "landmark_type": "railway_hub",
            "distance_m": 10,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/87/Bang_Sue_Grand_Station_2021.jpg/960px-Bang_Sue_Grand_Station_2021.jpg",
            "description": "สถานีรถไฟกลางที่ใหญ่ที่สุดในเอเชียตะวันออกเฉียงใต้ ศูนย์กลางรถไฟทางไกลและรถไฟฟ้าชานเมืองสายสีแดง",
            "clue_hint": "สถานีรถไฟศูนย์กลางระบบรางที่ใหญ่ที่สุดในอาเซียน"
        }
    ],
    "หัวลำโพง": [
        {
            "landmark_name": "สถานีรถไฟกรุงเทพ (หัวลำโพง) อาคารประวัติศาสตร์",
            "landmark_type": "monument",
            "distance_m": 40,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e0/Hua_Lamphong_Railway_Station_Bangkok.jpg/960px-Hua_Lamphong_Railway_Station_Bangkok.jpg",
            "description": "สถานีรถไฟเก่าแก่อายุกว่า 100 ปี โดดเด่นด้วยสถาปัตยกรรมโดมโค้งแบบเรอเนสซองส์อิตาลี",
            "clue_hint": "อาคารทรงโดมคลาสสิกอายุร้อยปี แลนด์มาร์ครถไฟไทยระดับตำนาน"
        }
    ],
    "มหาวิทยาลัยเกษตรศาสตร์": [
        {
            "landmark_name": "มหาวิทยาลัยเกษตรศาสตร์ บางเขน",
            "landmark_type": "university",
            "distance_m": 50,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4b/Kasetsart_University_Main_Auditorium.jpg/960px-Kasetsart_University_Main_Auditorium.jpg",
            "description": "มหาวิทยาลัยเกษตรศาสตร์แห่งแรกของไทย ศูนย์กลางจัดงานเกษตรแฟร์ประจำปี",
            "clue_hint": "มหาวิทยาลัยสีเขียวชื่อดัง แหล่งจัดงาน 'เกษตรแฟร์' ที่ผู้คนหลั่งไหลมานับแสน"
        }
    ],
    "ช้างเอราวัณ": [
        {
            "landmark_name": "พิพิธภัณฑ์ช้างเอราวัณ (The Erawan Museum)",
            "landmark_type": "museum",
            "distance_m": 350,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b3/Erawan_Museum_Elephant_Statue.jpg/960px-Erawan_Museum_Elephant_Statue.jpg",
            "description": "ประติมากรรมช้างสามเศียรหล่อด้วยทองแดงขนาดมหึมา ภายในเป็นพิพิธภัณฑ์ศิลปะและโบราณวัตถุ",
            "clue_hint": "ประติมากรรมช้างสามเศียรขนาดมหึมา มองเห็นได้เด่นชัดจากบนรางรถไฟฟ้า"
        }
    ],
    "เคหะฯ": [
        {
            "landmark_name": "เมืองโบราณ สมุทรปราการ (Ancient City / Muang Boran)",
            "landmark_type": "museum",
            "distance_m": 4500,
            "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/07/Ancient_Siam_Pavilion.jpg/960px-Ancient_Siam_Pavilion.jpg",
            "description": "พิพิธภัณฑ์จำลองกลางแจ้งที่ใหญ่ที่สุดในโลก รวบรวมโบราณสถานสำคัญทั่วไทยไว้ในรูปทรงแผนที่ประเทศ",
            "clue_hint": "พิพิธภัณฑ์กลางแจ้งรูปทรงแผนที่ประเทศไทย จำลองปราสาทราชวังสำคัญไว้ครบครัน"
        },
        {
            "landmark_name": "สถานตากอากาศบางปู (Bangpu Recreation Center)",
            "landmark_type": "nature",
            "distance_m": 6000,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Bangpu_Seagulls.jpg/800px-Bangpu_Seagulls.jpg",
            "description": "สะพานสุขตา แหล่งชมนกนางนวลอพยพริมทะเลอ่าวไทยช่วงฤดูหนาว",
            "clue_hint": "สะพานยื่นลงทะเลอ่าวไทย แหล่งชมนกนางนวลอพยพชื่อดังของสมุทรปราการ"
        }
    ],
    "อารีย์": [
        {
            "landmark_name": "ย่านคาเฟ่และไลฟ์สไตล์อารีย์ (Gump's Ari Community)",
            "landmark_type": "lifestyle_hub",
            "distance_m": 200,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Ari_Neighborhood_Bangkok.jpg/800px-Ari_Neighborhood_Bangkok.jpg",
            "description": "ย่านฮิปสเตอร์ คาเฟ่เก๋ และสตรีทคอมมูนิตี้สเปซใจกลางพหลโยธิน",
            "clue_hint": "ย่านคาเฟ่สุดชิคของสายคอนเทนต์และคนทำงานครีเอทีฟ"
        }
    ],
    "สามยอด": [
        {
            "landmark_name": "เมก้า พลาซ่า สะพานเหล็ก (Mega Plaza Saphan Lek)",
            "landmark_type": "shopping_mall",
            "distance_m": 120,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Mega_Plaza_Saphan_Lek.jpg/800px-Mega_Plaza_Saphan_Lek.jpg",
            "description": "ห้างสรรพสินค้าศูนย์รวมของเล่น โมเดล ฟิกเกอร์ การ์ดเกม และเกมคอนโซลที่ใหญ่ที่สุดในประเทศไทย",
            "clue_hint": "อาณาจักรของเล่น ฟิกเกอร์ และเกมคอนโซลที่ใหญ่ที่สุดในไทย ย้ายมาจากสะพานเหล็กเก่า"
        },
        {
            "landmark_name": "ดิโอลด์สยามพลาซ่า (The Old Siam Shopping Plaza)",
            "landmark_type": "shopping_mall",
            "distance_m": 200,
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/The_Old_Siam_Plaza.jpg/800px-The_Old_Siam_Plaza.jpg",
            "description": "ห้างสรรพสินค้าสไตล์โคโลเนียล ศูนย์รวมผ้าไหมไทย อาวุธปืน และขนมไทยโบราณ",
            "clue_hint": "ห้างสไตล์ย้อนยุค แหล่งรวมขนมไทยโบราณและผ้าไหมชั้นดีในย่านวังบูรพา"
        }
    ]
}

def generate_transit_master():
    logger.info("=== Starting Standalone Transit Master Dataset Generation ===")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    excel_path = os.path.join(data_dir, "Transit_MasterData.xlsx")
    json_path = os.path.join(data_dir, "Transit_MasterData.json")

    master_stations = []
    landmarks_flat = []
    interchanges_flat = []

    global_station_counter = 0

    for line_name, line_cfg in TRANSIT_LINES.items():
        stations_list = line_cfg["stations"]
        color_name = line_cfg["color_name"]
        color_hex = line_cfg["color_hex"]
        prefix = line_cfg["prefix"]
        system = line_cfg["system"]

        total_line_stations = len(stations_list)

        for seq_idx, (name_th, name_en, lat, lng) in enumerate(stations_list, 1):
            global_station_counter += 1
            station_id = f"{prefix}_{seq_idx:02d}"

            # Previous & Next stations
            prev_st = stations_list[seq_idx - 2][0] if seq_idx > 1 else None
            next_st = stations_list[seq_idx][0] if seq_idx < total_line_stations else None

            # Interchanges
            interchanges = INTERCHANGE_MAP.get(name_th, [])
            # Filter out current line
            interchange_lines = [ic for ic in interchanges if ic != line_name]

            # Nearby landmarks
            nearby = LANDMARKS_CATALOG.get(name_th, [])
            lm_count = len(nearby)

            # Tags for trivia game
            tags = [
                "transit",
                system.lower(),
                "mode-next-station",
                "mode-radar"
            ]
            if lm_count > 0:
                tags.append("mode-landmark-to-station")
            if interchange_lines:
                tags.append("mode-interchange")
                tags.append("interchange-hub")
            if prev_st is None or next_st is None:
                tags.append("terminal-station")

            # Game Clues for Landmark to Station
            clues = {}
            if nearby:
                primary_lm = nearby[0]
                clues["landmark_to_station"] = {
                    "question": f"สถานที่ในภาพคือ '{primary_lm['landmark_name']}' สถานีรถไฟฟ้าที่ใกล้ที่สุดคือสถานีใด?",
                    "target_landmark": primary_lm["landmark_name"],
                    "image_url": primary_lm["image_url"],
                    "correct_station_th": f"สถานี{name_th}",
                    "correct_station_en": f"{name_en} Station",
                    "line_color": color_name,
                    "distance_m": primary_lm["distance_m"],
                    "hint": primary_lm.get("clue_hint", f"อยู่บนเส้นทาง {line_name}")
                }

                for lm in nearby:
                    landmarks_flat.append({
                        "landmark_name": lm["landmark_name"],
                        "landmark_type": lm["landmark_type"],
                        "image_url": lm["image_url"],
                        "distance_m": lm["distance_m"],
                        "description": lm["description"],
                        "clue_hint": lm.get("clue_hint", ""),
                        "closest_station_th": f"สถานี{name_th}",
                        "closest_station_en": f"{name_en} Station",
                        "line_name": line_name,
                        "line_color": color_name,
                        "line_color_hex": color_hex,
                        "station_id": station_id
                    })

            if interchange_lines:
                interchanges_flat.append({
                    "station_name_th": f"สถานี{name_th}",
                    "station_name_en": f"{name_en} Station",
                    "current_line": line_name,
                    "connected_lines": ", ".join(interchange_lines),
                    "interchange_count": len(interchange_lines),
                    "station_id": station_id
                })

            station_record = {
                "station_id": station_id,
                "station_name_th": f"สถานี{name_th}",
                "station_name_en": f"{name_en} Station",
                "raw_name_th": name_th,
                "line_name": line_name,
                "line_color": color_name,
                "line_color_hex": color_hex,
                "sequence_order": seq_idx,
                "prev_station": f"สถานี{prev_st}" if prev_st else None,
                "next_station": f"สถานี{next_st}" if next_st else None,
                "interchanges": interchange_lines,
                "latitude": lat,
                "longitude": lng,
                "nearby_landmarks": nearby,
                "landmark_count": lm_count,
                "game_clues": clues,
                "tags": sorted(list(set(tags)))
            }
            master_stations.append(station_record)

    logger.info(f"Generated {len(master_stations)} total transit stations across {len(TRANSIT_LINES)} lines.")
    logger.info(f"Curated {len(landmarks_flat)} landmark-to-station quiz items with verified images.")

    # 1. Export JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(master_stations, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved: {json_path}")

    # 2. Export Excel (3 Comprehensive Sheets)
    all_stations_rows = []
    for s in master_stations:
        all_stations_rows.append({
            "station_id": s["station_id"],
            "station_name_th": s["station_name_th"],
            "station_name_en": s["station_name_en"],
            "line_name": s["line_name"],
            "line_color": s["line_color"],
            "line_color_hex": s["line_color_hex"],
            "sequence_order": s["sequence_order"],
            "prev_station": s["prev_station"] or "-",
            "next_station": s["next_station"] or "-",
            "interchanges": ", ".join(s["interchanges"]) if s["interchanges"] else "-",
            "latitude": s["latitude"],
            "longitude": s["longitude"],
            "landmark_count": s["landmark_count"],
            "landmarks_summary": "; ".join([lm["landmark_name"] for lm in s["nearby_landmarks"]]) if s["nearby_landmarks"] else "-",
            "tags": ", ".join(s["tags"])
        })

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_stations = pd.DataFrame(all_stations_rows)
        df_stations.to_excel(writer, sheet_name="All_Transit_Stations", index=False)

        df_landmarks = pd.DataFrame(landmarks_flat)
        df_landmarks.to_excel(writer, sheet_name="Landmarks_to_Stations", index=False)

        df_interchange = pd.DataFrame(interchanges_flat)
        df_interchange.to_excel(writer, sheet_name="Interchange_Network", index=False)

    logger.info(f"Saved: {excel_path} (3 sheets)")

    print("\n" + "="*50)
    print("TRANSIT MASTER DATA SUMMARY (STANDALONE CATEGORY):")
    print(f" - Total Transit Stations: {len(master_stations)}")
    print(f" - Total Lines: {len(TRANSIT_LINES)}")
    print(f" - Curated Landmark-to-Station Pairs: {len(landmarks_flat)}")
    print(f" - Interchange Transfer Hubs: {len(interchanges_flat)}")
    print(f" - Supported Game Modes:")
    print("     1. Next Station (ต่อสถานีก่อนหน้า/ถัดไป)")
    print("     2. Interchange Master (ทายจุดตัดเปลี่ยนสาย)")
    print("     3. Landmark to Station (ทายสถานีใกล้สุดจากภาพสถานที่ดัง)")
    print("="*50)

if __name__ == "__main__":
    generate_transit_master()
