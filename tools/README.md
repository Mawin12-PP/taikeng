# 🛠️ Tools & Verification Utilities

โฟลเดอร์นี้รวบรวมสคริปต์ Utility, ตัวตรวจสอบคุณภาพข้อมูล (Verification Scripts), และไฟล์แคชที่ใช้ในการตรวจสอบความถูกต้อง 100% ของแต่ละชุดข้อมูล

---

## 📂 รายชื่อและหน้าที่ของสคริปต์ในโฟลเดอร์ `tools/`

### 1. 🚇 หมวดระบบขนส่งมวลชน (Bangkok Transit Utilities)
* **`fetch_verified_transit_images.py`**: ยิง HTTP Verification ดึงและทดสอบ URL ภาพแลนด์มาร์กเชื่อมต่อสถานีรถไฟฟ้าให้ได้ **HTTP 200 OK**
* **`apply_verified_transit_images.py`**: นำผลลัพธ์ภาพที่ผ่านการตรวจสอบมาบันทึกลงฐานข้อมูลรถไฟฟ้า
* **`finalize_transit_images.py`**: ตรวจสอบขั้นสุดท้ายของภาพแลนด์มาร์กทั้งหมด 64 แห่ง
* **`update_transit_images.py`**: อัปเดตชุดรูปภาพความละเอียดสูงจาก Wikimedia Commons
* **`sync_exact_transit.py`**: ซิงค์พิกัดละติจูด/ลองจิจูดและสถานีเชื่อมต่อ (Interchanges) ให้ตรงกับโครงข่ายจริง 10 สาย

### 2. 🌍 หมวดภูมิศาสตร์และแลนด์มาร์กโลก (Geography Utilities)
* **`build_world_landmarks.py`**: รวมข้อมูล 85 สิ่งมหัศจรรย์แลนด์มาร์กโลก พร้อมคำนวณระยะทาง Haversine และ Bearing
* **`validate_geography_data.py`**: สคริปต์ Automated Test ตรวจสอบความถูกต้องของ 77 จังหวัดใน `Geography_MasterData.json`:
  - ตรวจสอบคำขวัญแท้ตามประกาศราชการ/กระทรวงมหาดไทย 100% (Zero Hallucination)
  - ตรวจสอบระบบ Masking: ทุกจังหวัดต้องถูกเซนเซอร์คำตอบหรือคีย์เวิร์ดเฉลยด้วย `[_____]` ห้ามหลุด (`masked_slogan != motto_full`)
  - ตรวจสอบความสมมาตรของพรมแดนเชื่อมต่อ (`adjacent_provinces`): หากจังหวัด A มีพรมแดนติดกับ B แล้ว B ต้องมีพรมแดนติดกับ A เสมอ 100% (Bidirectional / Symmetric Graph)

### 3. 🎵 หมวดดนตรีและเนื้อเพลง (Music & Lyrics Anti-Hallucination Tools)
* **`validate_music_lyrics.py`**: สคริปต์ Automated Test ตรวจสอบความถูกต้องของเนื้อเพลง 900 เพลงใน `Music_MasterData.json` แบบ Zero Hallucination:
  - ตรวจสอบว่าเพลงที่มี `is_verified = True` จะต้องมีเนื้อเพลงท่อนฮุกจริง 100%
  - ตรวจสอบ `missing_word` ว่าต้องอยู่ในท่อนฮุก และห้ามซ้ำ/สปอยล์ชื่อเพลง 100%
  - สแกนและบล็อกวลีแต่งเลียนแบบ (Banned Synthetic Phrases) ถาวร
* **`add_verified_song_lyrics.py`**: เครื่องมือเพิ่มเนื้อเพลงใหม่ในอนาคต (Future-Proof Tool) รองรับทั้งแบบ Interactive และ CLI พร้อม Guardrails ตรวจจับข้อผิดพลาดก่อนบันทึกและซิงค์ JSON/Excel อัตโนมัติ
* **`fix_music_missing_word.py`**: *(Deprecated)* แจ้งเตือนไม่ให้ใช้งานสคริปต์สุ่มคำแบบเดิม เพื่อป้องกันการปนเปื้อนของเนื้อเพลงที่ไม่ได้มาตรฐาน

### 4. 🏷️ หมวดโลโก้แบรนด์ (Logo Trivia Utilities)
* **`resolve_all_100_logos.py`**: ดึงลิงก์ SVG/PNG Vector คุณภาพสูงและ Official CI Hex Codes จาก Wikimedia Commons
* **`test_logo_finder.py`**: สคริปต์ค้นหาไฟล์ภาพโลโก้แบรนด์ระดับโลก
* **`test_logo_urls.py`**: ทดสอบการเข้าถึง HTTP 200 ของ URL โลโก้แบรนด์ทั้งหมด 163 แบรนด์

---

## 📦 ไฟล์แคชข้อมูล (Verified Cache Assets)
* **`verified_transit_images.json`**: แคชผลการทดสอบ HTTP 200 ของภาพแลนด์มาร์กรถไฟฟ้า
* **`verified_world_landmarks.json`**: แคชข้อมูลแลนด์มาร์กโลกพร้อมภาพประกอบ
