# Trivia Game - Master Database & Real-Time Engine

ระบบฐานข้อมูล Data Pipeline และ Assets ระดับโปรดักชันสำหรับเกม Trivia รองรับ Next.js, Supabase (PostgreSQL), และ Web Audio API ครบทั้ง 8 หมวดหมู่เกมหลัก:
1. **Bangkok Transit (หมวดรถไฟฟ้า กทม. 10 สาย)**
2. **Geography & World Landmarks (หมวดภูมิศาสตร์ 77 จังหวัด และแลนด์มาร์กโลก)**
3. **Music & Audio Stem Player (หมวดดนตรีและแยกไลน์เสียง DSP ฟรี 100%)**
4. **Phonetic Decoder (มินิเกมถอดรหัสเสียงคำศัพท์ 52 ประเทศทั่วโลก)**
5. **Logo Trivia (มินิเกมทายแบรนด์ดังระดับโลก & แบรนด์ไทยยอดฮิต)**
6. **Picture Reveal (มินิเกมเปิดภาพทายคำ 7 หมวดหมู่ยอดนิยม)**
7. **English Proficiency Master (เกมฝึกภาษาอังกฤษ 8 โหมดการเล่น CEFR A1-C2)**
8. **WordGame Vocabulary (คลังคำศัพท์ 530 คำ สำหรับ Hangman, Spelling Bee, Anagram)**

---

## 📁 โครงสร้างโปรเจกต์ที่จัดระเบียบใหม่ (Directory Structure)

```text
trivia-backend/
├── data/                             # Master Datasets (Excel, JSON & TSV พร้อมใช้งาน)
│   ├── README.md                     # เอกสารรายละเอียดชุดข้อมูลใน data/
│   ├── Transit_MasterData.xlsx       # 192 สถานี, 64 Landmarks, 36 Interchanges
│   ├── Transit_MasterData.json
│   ├── Geography_MasterData.xlsx     # 77 จังหวัด, 65 ที่เที่ยวไทย, 85 แลนด์มาร์กโลก, 250 ประเทศ (พร้อมชื่อไทยและคำใบ้ครบ 100%)
│   ├── Geography_MasterData.json
│   ├── Music_MasterData.xlsx         # 1,260 เพลงฮิต, 981 ท่อนฮุกแท้ 100% จาก LRCLIB API & Curated, 30s Audio Previews
│   ├── Music_MasterData.json
│   ├── Phonetic_Decoder_MasterData.xlsx  # 624 คำศัพท์ 52 ประเทศทั่วโลก (8 Sheets)
│   ├── Phonetic_Decoder_MasterData.json
│   ├── Logo_MasterData.xlsx          # 163 แบรนด์ดังระดับโลก & แบรนด์ไทยยอดฮิต (พร้อม zoom_config & is_color_playable)
│   ├── Logo_MasterData.json
│   ├── Picture_MasterData.xlsx       # 210 ข้อ 7 หมวดหมู่ สำหรับมินิเกมเปิดภาพทายคำ (ภาพโมเดล/ฉากจริงจาก Wikimedia Commons)
│   ├── Picture_MasterData.json
│   ├── English_MasterData.xlsx       # 400 ข้อ 8 โหมด สำหรับเกมฝึกภาษาอังกฤษ (English Proficiency Master CEFR A1-C2 โหมดละ 50 ข้อ)
│   ├── English_MasterData.json
│   ├── WordGame_MasterData.tsv       # 530 คำศัพท์ภาษาอังกฤษ (TSV Tab-Separated สำหรับ Hangman, Spelling Bee, Anagram)
│   ├── WordGame_MasterData.xlsx
│   └── WordGame_MasterData.json
│
├── generators/                       # Pipeline สร้างชุดข้อมูล (ETL & Generators)
│   ├── README.md                     # คู่มือการรัน Generator Pipelines
│   ├── generate_transit_master.py    # Pipeline สร้างข้อมูลรถไฟฟ้า 10 สาย
│   ├── generate_geo_master.py        # Pipeline สร้างข้อมูลภูมิศาสตร์
│   ├── geo_thailand_data.py          # ฐานข้อมูล 77 จังหวัดและพิกัด
│   ├── generate_music_master.py      # Pipeline สร้างข้อมูลเพลง 900 เพลง
│   ├── generate_phonetic_decoder.py  # Pipeline สร้างข้อมูล Phonetic 624 รายการ
│   ├── generate_logo_master.py       # Pipeline สร้างข้อมูล Logo Trivia 163 แบรนด์
│   ├── generate_picture_master.py    # Pipeline สร้างข้อมูล Picture Reveal 210 ข้อ (หมวดละ 30 ข้อ)
│   ├── generate_english_master.py    # Pipeline สร้างข้อมูล English Proficiency 80 ข้อ (โหมดละ 10 ข้อ)
│   ├── generate_wordgame_master.py   # Pipeline สร้างข้อมูล WordGame 530 คำ (14 หมวดหมู่ A1-B2)
│   ├── wordgame_data/                # โมดูลข้อมูลคำศัพท์แยกตามกลุ่มหมวดหมู่
│   └── phonetic_data/                # 5 โมดูลคลังคำศัพท์แยกตามทวีป/ภูมิภาค
│
├── database/                         # ฐานข้อมูลและการเชื่อมต่อ Supabase
│   ├── README.md                     # เอกสารกำกับระบบฐานข้อมูล
│   ├── schema.sql                    # PostgreSQL DDL Schema ครบ 11 ตาราง พร้อมฟังก์ชัน & Views
│   └── ingest_supabase.py            # สคริปต์ Batch Upsert นำเข้าข้อมูลสู่ Supabase อัตโนมัติ
│
├── audio_engine/                     # ระบบเสียงและคอมโพเนนต์ Next.js (โหมดที่ 9)
│   ├── StemAudioPlayer.tsx           # React Component เล่นเสียงแยก Bass/Vocal/Drums
│   ├── stem_audio_engine.ts          # DSP Audio Engine ทำงานบน Client-Side ฟรี 100%
│   └── stem_separator_offline.py     # สคริปต์ Demucs แยกเสียงออฟไลน์ (อุปกรณ์เสริม)
│
├── tools/                            # สคริปต์ Utility และตัวตรวจสอบคุณภาพข้อมูล
│   ├── README.md                     # รายละเอียดสคริปต์และตัวตรวจสอบ
│   ├── fetch_verified_transit_images.py
│   ├── sync_exact_transit.py
│   ├── build_world_landmarks.py
│   ├── fix_music_missing_word.py
│   └── ...
│
├── .gitignore                        # Git Ignore Rules
├── .env.example                      # ตัวอย่างการตั้งค่า Environment Variables
├── requirements.txt                  # Python Dependencies
└── README.md                         # คู่มือโปรเจกต์
```

---

## 📊 สรุปชุดข้อมูล Master Data ใน `data/`

| หมวดหมู่ | ไฟล์ข้อมูล | จำนวนข้อมูล | จุดเด่นและระบบความถูกต้อง |
| :--- | :--- | :---: | :--- |
| **🚇 Transit** | `Transit_MasterData.xlsx`<br>`Transit_MasterData.json` | 192 สถานี<br>(64 Landmarks) | • โครงข่ายรถไฟฟ้า กทม. 10 สาย (BTS, MRT, ARL, สายสีแดง) ไม่มี รฟท. ทางไกล<br>• ภาพสถานที่แลนด์มาร์กเชื่อมต่อสถานีผ่านการทดสอบ **HTTP 200 OK 100%** |
| **🌍 Geography** | `Geography_MasterData.xlsx`<br>`Geography_MasterData.json` | 477 รายการ | • 77 จังหวัด, 65 สถานที่ท่องเที่ยวไทย, 85 สิ่งมหัศจรรย์แลนด์มาร์กโลก, 250 ประเทศ<br>• คำขวัญประจำจังหวัดทางการ 100% (กระทรวงมหาดไทย/ราชบัณฑิตยสภา) ไร้คำขวัญแต่งปลอม<br>• เซนเซอร์คำขวัญ (`masked_slogan`) ครบ 77 จังหวัด 100% ป้องกันการหลุดคำเฉลย<br>• กราฟพรมแดนจังหวัดติดกัน (`adjacent_provinces`) สมมาตร 100% รองรับ Border Chain<br>• ครบ 250 ประเทศ พร้อมชื่อภาษาไทย (`name_th`) เมืองหลวง (`capital_th`) และคำใบ้ 100% |
| **🎵 Music** | `Music_MasterData.xlsx`<br>`Music_MasterData.json` | Dynamic Pool<br>(กำลังคัดสรร) | • เพลงฮิตระดับตำนานและกระแสนิยม (ไทยคลาสสิก, Hip-Hop, T-Pop, Indie, K-Pop, Global Pop, ไวรัลไทย)<br>• ลิงก์เสียงพรีวิว 30 วินาที และภาพปกแท้จาก iTunes / Deezer ครบถ้วน 100%<br>• ท่อนฮุกแท้ผ่านการตรวจสอบความถูกต้อง พร้อมฟิลด์ `is_verified` คัดกรองโหมดเนื้อเพลงอย่างปลอดภัย<br>• รองรับ Web Audio DSP Engine (สปีด 1.5x / สโลว์ 0.65x / Reverse) และ Karaoke Mode (Instrumental)<br>• คำเว้นวรรค **(ไม่ซ้ำ ไม่สปอยล์ชื่อเพลง และไม่มีคำหลุด 100%)** |
| **🔤 Phonetic** | `Phonetic_Decoder_MasterData.xlsx`<br>`Phonetic_Decoder_MasterData.json` | 624 คำศัพท์<br>(52 ประเทศ) | • 52 ประเทศทั่วโลก แต่ละประเทศมี 12 คำพอดี (Min 10, Max 15)<br>• หมวดหมู่วัฒนธรรมเฉพาะตัว<br>• รองรับ Hangman Dash `^[a-z]+( [a-z]+)*$` 100%<br>• Google Translate TTS Audio URL ใช้งานได้ทันที |
| **🏷️ Logo** | `Logo_MasterData.xlsx`<br>`Logo_MasterData.json` | 163 แบรนด์ | • 163 แบรนด์ระดับโลกและแบรนด์ไทยยอดฮิต (Tech, F&B, Retail ฯลฯ)<br>• มี `zoom_config` พิกัดโฟกัสภาพสำหรับโหมด Logo Snippet ครบ 163 แบรนด์<br>• คัดกรอง `is_color_playable` (149 แบรนด์สี CI ชัดเจน, 14 แบรนด์ขาวดำ/เทา) |
| **🖼️ Picture Reveal** | `Picture_MasterData.xlsx`<br>`Picture_MasterData.json` | 210 ข้อ | • มินิเกมเปิดภาพทายคำ 7 หมวดหมู่ยอดฮิต (หมวดละ 30 ข้อ)<br>• ภาพโมเดล คอสเพลย์ และพร็อพภาพยนตร์จริงจาก Wikimedia Commons (ไม่มีภาพ Text Logo สปอยล์)<br>• คัดเฉพาะสิ่งที่คนไทยรู้จักแมสสุดๆ พร้อมคำใบ้และ Accept Aliases ครบครัน |
| **📚 English Proficiency** | `English_MasterData.xlsx`<br>`English_MasterData.json` | 400 ข้อ | • เกมฝึกภาษาอังกฤษ 8 โหมดการเล่น (โหมดละ 50 ข้อ รวม 400 ข้อ)<br>• โหมด Visual Vocab มีลิงก์ `image_url` รูปภาพจริงความละเอียด 500px ครบถ้วน<br>• กระจายระดับความยาก Basic (118 ข้อ), Intermediate (172 ข้อ), Advanced (110 ข้อ)<br>• เฉลยภาษาไทยละเอียดที่สุด อธิบายไวยากรณ์ รากศัพท์ และวิเคราะห์ตัวเลือกหลอกแบบ 100% |
| **🔤 WordGame (Hangman/Anagram)** | `WordGame_MasterData.tsv`<br>`WordGame_MasterData.xlsx`<br>`WordGame_MasterData.json` | 530 คำศัพท์ | • 530 คำศัพท์ (A1-B2) พิมพ์ใหญ่ ความยาว 4-10 ตัวอักษร 14 หมวดหมู่<br>• คำใบ้ EN เข้าใจง่าย และคำใบ้ TH ที่ไม่มีคำเฉลยปะปน 100% ออกแบบสำหรับ Hangman, Spelling Bee, Anagram |

---

## 🎮 สรุปการรองรับกลไกเกมครบทั้ง 4 หมวด

### 1. 🚇 หมวด Bangkok Transit (รถไฟฟ้าแยกเดี่ยว)
* **Landmark to Station (สถานีไหนใกล้สุด)**: โชว์ภาพสถานที่ไลฟ์สไตล์ (จตุจักร, ศาลเอราวัณ, เมกาบางนา, ICONSIAM) แล้วให้ทายสถานีที่ใกล้ที่สุด
* **Next Station**: ทายสถานีถัดไป/ก่อนหน้าตามลำดับจริง
* **Transit Interchange**: ทายจุดเชื่อมต่อสายรถไฟฟ้า (เช่น สยาม, อโศก, เตาปูน)

### 2. 🌍 หมวด Geography & Locations (ภูมิศาสตร์ล้วน)
* **Distance & Bearing**: ทายจังหวัด หากผิดจะคำนวณระยะทาง (กม.) และทิศทาง (N, NE, E...)
* **Border Chain**: เกมต่อจังหวัดที่มีอาณาเขตติดกัน (`check_is_adjacent`)
* **World Landmark & Flag Master**: ทายแลนด์มาร์กโลกและธงชาติ

### 3. 🎵 หมวด Music & Audio DSP (ดนตรีและเกมเพลง)
* **Classic Audio Trivia (เกมทายเพลงธรรมดา)**: เปิดเสียงเพลงพรีวิวปกติ 15-30s ให้ฟังโดยตรง แล้วตอบชื่อเพลง/ศิลปิน
* **Music Wordle (Deduction)**: พิมพ์สืบหาเพลงปริศนา มีแถบสีเขียว/เหลือง/เทา ใบ้ตาม 5 คุณสมบัติ (ศิลปิน, แนวเพลง, ยุค, ภาษา, รูปแบบศิลปิน)
* **Distorted Playback**: ปรับ Speed 1.5x, Slow 0.65x หรือ Reverse ผ่าน Web Audio API
* **Karaoke Mode (Instrumental Track)**: ตัดเสียงร้องออก ฟังเฉพาะดนตรีบรรเลง รองรับทั้ง Web Audio DSP และ Offline Demucs Pipeline
* **Fill in the Blank**: เติมคำที่หายไป 1 คำในท่อนฮุก (Strict Typing)
* **Deadpan TTS**: ฟังบอท AI อ่านเนื้อเพลงเสียงโมโนโทน ไร้ทำนอง แล้วทายชื่อเพลง
* **Cross-Translate (คำแปลฮุกข้ามภาษา)**: แปลเนื้อเพลงตรงตัวทีละบรรทัด (TH ↔ EN) พร้อมระบบเซนเซอร์ชื่อเพลง `[___]`
* **Odd One Out**: หาเพลงแกะดำที่ไม่เข้าพวกจาก 4 ตัวเลือก (แนวเพลง, ยุค, ศิลปิน)
* **Mashup Chaos**: เปิด 2 เพลงทับซ้อนกันพร้อมกัน แล้วทายให้ถูกทั้ง 2 เพลง (เพลงละ 5 คะแนน)

### 4. 🔤 หมวด Phonetic Decoder (ถอดรหัสเสียงภาษาโลก)
* **Listen & Romanize**: ฟังเสียงเจ้าของภาษาผ่าน Google Translate TTS แล้วพิมพ์คำอ่านเป็นอักษรภาษาอังกฤษ
* **Hangman UI**: ระบบ Dash ขีดช่องว่างคำตอบ พร้อมคำแปลภาษาไทย คำอ่านไทย และเกร็ดความรู้ทางวัฒนธรรม

---

## 🚀 วิธีการใช้งานและการนำเข้า Supabase

### 1. ติดตั้ง Dependencies
```bash
cd /Users/waranyapaleang/.gemini/antigravity/scratch/trivia-backend
source venv/bin/activate
pip install -r requirements.txt
```

### 2. รัน SQL Schema บน Supabase
คัดลอกคำสั่งจาก `database/schema.sql` ไปรันใน **Supabase SQL Editor** เพื่อสร้างตาราง:
* `geo_locations`
* `transit_stations`
* `music_tracks`
* `phonetic_vocabulary`
* ฟังก์ชันคำนวณระยะทาง `calculate_haversine_distance_km` และวิว `vw_landmark_to_station_quiz`

### 3. รัน Batch Ingestion นำเข้าฐานข้อมูล
ตั้งค่า URL และ Service Key ในไฟล์ `.env`:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

รันสคริปต์อัปโหลดข้อมูลทั้ง 4 หมวดอัตโนมัติ:
```bash
python3 database/ingest_supabase.py
```
*(หรือรัน `python3 ingest_supabase.py` จากโฟลเดอร์ Root ได้เช่นกัน)*

---

## 🔄 วิธีการรัน Generator Pipeline ใหม่ (เมื่อต้องการอัปเดตข้อมูล)

* **สร้างข้อมูล Phonetic Decoder (624 รายการ)**:
  ```bash
  PYTHONPATH=generators python3 generators/generate_phonetic_decoder.py
  ```
* **สร้างข้อมูล Bangkok Transit**:
  ```bash
  PYTHONPATH=generators python3 generators/generate_transit_master.py
  ```
* **สร้างข้อมูล Geography**:
  ```bash
  PYTHONPATH=generators python3 generators/generate_geo_master.py
  ```
* **สร้างข้อมูล Music**:
  ```bash
  PYTHONPATH=generators python3 generators/generate_music_master.py
  ```
* **สร้างข้อมูล Logo Trivia**:
  ```bash
  python3 generators/generate_logo_master.py
  ```
* **สร้างข้อมูล Picture Reveal (210 ข้อ)**:
  ```bash
  python3 generators/generate_picture_master.py
  ```
* **สร้างข้อมูล English Proficiency (80 ข้อ 8 โหมด)**:
  ```bash
  python3 generators/generate_english_master.py
  ```
* **สร้างข้อมูล WordGame Vocabulary (530 คำ 14 หมวดหมู่)**:
  ```bash
  python3 generators/generate_wordgame_master.py
  ```
