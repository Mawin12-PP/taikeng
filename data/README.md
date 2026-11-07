# 📊 Master Datasets

โฟลเดอร์นี้เป็นศูนย์กลางจัดเก็บไฟล์ข้อมูล Master Data ระดับ Production ทั้งหมดของระบบ Trivia Game ในรูปแบบไฟล์ Excel (.xlsx), JSON (.json) และ TSV (.tsv)

---

## 📑 สรุป 8 ชุดข้อมูล Master Data

| ชุดข้อมูล | ไฟล์ | จำนวน | รายละเอียด |
| :--- | :--- | :---: | :--- |
| **1. 🚇 Bangkok Transit** | `Transit_MasterData.xlsx`<br>`Transit_MasterData.json` | 192 สถานี<br>(64 Landmarks) | โครงข่ายรถไฟฟ้า กทม. 10 สาย พิกัด และภาพสถานที่แลนด์มาร์กเชื่อมต่อ HTTP 200 OK |
| **2. 🌍 Geography** | `Geography_MasterData.xlsx`<br>`Geography_MasterData.json` | 477 รายการ | 77 จังหวัดไทย (คำขวัญทางการกระทรวงมหาดไทย 100%, Masked Slogan ปิดคำใบ้สปอยล์ 100%, พรมแดนติดกันแบบสมมาตร Symmetric 100%), 65 สถานที่เที่ยวไทย, 85 สิ่งมหัศจรรย์โลก, 250 ประเทศทั่วโลกพร้อมชื่อไทยราชบัณฑิตยสภา (`name_th`) และคำใบ้ภาษาไทย (`hints.capital_th`, `hints.clue`) ครบถ้วน 100% |
| **3. 🎵 Music** | `Music_MasterData.xlsx`<br>`Music_MasterData.json` | Dynamic Pool<br>(กำลังคัดสรร) | คลังเพลงฮิตครอบคลุมศิลปินไทยและสากล (ไทยคลาสสิก, Hip-Hop, T-Pop, Indie, K-Pop, Global Pop, ไวรัลไทย) พร้อมท่อนฮุกและเนื้อร้องแปลไทย เชื่อมต่อ Audio Preview 30s ภาพปก และรองรับ Web Audio DSP Engine + Offline Demucs Stem Separator ครบทั้ง 9 โหมดย่อย |
| **4. 🔤 Phonetic Decoder** | `Phonetic_Decoder_MasterData.xlsx`<br>`Phonetic_Decoder_MasterData.json` | 624 คำศัพท์ | 52 ประเทศทั่วโลก ประเทศละ 12 คำพอดี พร้อม Google Translate TTS Audio URL และ Hangman Dash |
| **5. 🏷️ Logo Trivia** | `Logo_MasterData.xlsx`<br>`Logo_MasterData.json` | 163 แบรนด์ | แบรนด์ดังระดับโลก & แบรนด์ไทยยอดฮิต พร้อมฟิลด์ `is_color_playable` (149 True / 14 False) และพิกัดจุดซูม `zoom_config` (`zoom_level`, `focus_x`, `focus_y`) รองรับโหมด Logo Snippet ครบ 100% |
| **6. 🖼️ Picture Reveal** | `Picture_MasterData.xlsx`<br>`Picture_MasterData.json` | 210 ข้อ | มินิเกมเปิดภาพทายคำ 7 หมวดหมู่ยอดฮิต พร้อมภาพจริงจาก Wikimedia Commons (HTTP 200 OK), ฟิลด์แฟล็ก `is_photo_verified` ตรวจสอบความถูกต้อง และ Accept Aliases ครบถ้วน |
| **7. 📚 English Proficiency** | `English_MasterData.xlsx`<br>`English_MasterData.json` | 400 ข้อ | 8 โหมดเกมฝึกภาษาอังกฤษ (โหมดละ 50 ข้อพอดี รวม 400 ข้อ) ครอบคลุมระดับ CEFR A1 ถึง C2 (TOEIC/IELTS) พร้อมภาพประกอบจริงจาก Wikimedia Commons และคำอธิบายเฉลยภาษาไทยเชิงลึก |
| **8. 🔤 WordGame Vocabulary** | `WordGame_MasterData.xlsx`<br>`WordGame_MasterData.tsv`<br>`WordGame_MasterData.json` | 530 คำศัพท์ | 530 คำ (A1-B2) ความยาว 4-10 ตัวอักษร แบ่งกลุ่มความยาก `difficulty_tier` ชัดเจน: Easy (232 คำ), Medium (206 คำ), Hard (92 คำ) สำหรับ Hangman, Spelling Bee, Anagram |
