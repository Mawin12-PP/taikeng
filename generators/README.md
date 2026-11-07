# ⚙️ Data Generators Pipeline (ETL)

โฟลเดอร์นี้รวบรวม Data Pipelines และสคริปต์ ETL สำหรับสร้างและอัปเดต Master Datasets ทั้งหมด 8 หมวดหมู่ ออกเป็นไฟล์ Excel (.xlsx), JSON (.json) และ TSV (.tsv) ลงในโฟลเดอร์ `data/`

---

## 🚀 สรุปสคริปต์ Generator ทั้ง 8 ชุดข้อมูล

| ลำดับ | สคริปต์ Generator | ชุดข้อมูลผลลัพธ์ (`data/`) | คำสั่งรัน |
| :---: | :--- | :--- | :--- |
| 1 | **`generate_transit_master.py`** | `Transit_MasterData.xlsx`<br>`Transit_MasterData.json` | `python3 generators/generate_transit_master.py` |
| 2 | **`generate_geo_master.py`** | `Geography_MasterData.xlsx`<br>`Geography_MasterData.json` | `python3 generators/generate_geo_master.py` |
| 3 | **`generate_music_master.py`** | `Music_MasterData.xlsx`<br>`Music_MasterData.json` | `python3 generators/generate_music_master.py` |
| 4 | **`generate_phonetic_decoder.py`** | `Phonetic_Decoder_MasterData.xlsx`<br>`Phonetic_Decoder_MasterData.json` | `python3 generators/generate_phonetic_decoder.py` |
| 5 | **`generate_logo_master.py`** | `Logo_MasterData.xlsx`<br>`Logo_MasterData.json` | `python3 generators/generate_logo_master.py` |
| 6 | **`generate_picture_master.py`** | `Picture_MasterData.xlsx`<br>`Picture_MasterData.json` | `python3 generators/generate_picture_master.py` |
| 7 | **`generate_english_master.py`** | `English_MasterData.xlsx`<br>`English_MasterData.json` | `python3 generators/generate_english_master.py` |
| 8 | **`generate_wordgame_master.py`** | `WordGame_MasterData.xlsx`<br>`WordGame_MasterData.json`<br>`WordGame_MasterData.tsv` | `python3 generators/generate_wordgame_master.py` |

---

## 📂 โฟลเดอร์โมดูลข้อมูลเฉพาะ (Data Modules)
* **`music_data/`**: โมดูลคลังเนื้อเพลงที่ผ่านการตรวจสอบจริง 100% (`verified_lyrics_registry.py`) ระบบ Zero-Hallucination
* **`phonetic_data/`**: โมดูลคลังคำศัพท์แยกตามภูมิภาค 5 ทวีป (52 ประเทศ) สำหรับ Phonetic Decoder
* **`wordgame_data/`**: โมดูลคลังคำศัพท์ 14 หมวดหมู่ (530 คำ A1-B2) สำหรับ Hangman / Spelling Bee / Anagram
* **`geo_thailand_data.py`**: ฐานข้อมูลพิกัดและคำขวัญ 77 จังหวัด
