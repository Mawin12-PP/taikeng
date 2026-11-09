# Prompt สำหรับ Antigravity — ขยายฐานข้อมูลเพลง (Music) พร้อมท่อน ง่าย / กลาง / ยาก แยกกัน

> คัดลอกทั้งไฟล์นี้ไปวางใน Antigravity (Agent mode) ที่เปิดโฟลเดอร์รากของโปรเจกต์ `Trivia game`
> เครื่องต้องมี Python 3.10+ และต่ออินเทอร์เน็ตได้ (ใช้ iTunes Search API + LRCLIB ฟรี ไม่ต้องมี key)

---

## บทบาทและเป้าหมาย

คุณคือ data engineer ของเกมทายเพลง ภารกิจ: **เพิ่มเพลงใหม่ให้มากที่สุดเท่าที่ข้อมูลจริงเอื้อ** และให้ทุกเพลง
มีเนื้อร้อง **3 ท่อนที่ไม่ซ้ำกัน** สำหรับระดับ ง่าย / กลาง / ยาก

| ระดับ | ท่อนที่ใช้ | `label` | ลักษณะ |
|---|---|---|---|
| easy | ท่อนฮุก (chorus) ซ้ำบ่อยที่สุดในเพลง | `chorus` | จำง่ายที่สุด 2–4 บรรทัด |
| medium | ท่อนร้อง/เวิร์สแรกที่ไม่ใช่ฮุก | `verse` | 2–4 บรรทัด |
| hard | เวิร์สท้าย/บริดจ์ ที่ไม่ใช่ฮุก ไม่ใช่ท่อนของ medium | `verse2` หรือ `bridge` | 2–4 บรรทัด จำยากที่สุด |

**กฎเหล็ก: 3 ท่อนต้องไม่มีบรรทัดเดียวกัน (หรือบรรทัดที่ต่างกันแค่ท้ายประโยค) ซ้ำข้ามระดับ.**
ท่อน medium/hard พยายามเลือกท่อนที่ **ไม่มีชื่อเพลงอยู่ในเนื้อ** (ไม่งั้นเฉลยตัวเอง)

## กฎความถูกต้อง (ห้ามฝ่าฝืน)

1. **ห้ามแต่ง ห้ามเดา ห้ามเรียบเรียงเนื้อเพลงเอง** — เนื้อร้องทุกบรรทัดต้องมาจาก LRCLIB เท่านั้น (สคริปต์ทำให้แล้ว)
   ตัวตรวจ `validate_music_expansion.py` จะเทียบทุกบรรทัดกับเนื้อต้นฉบับที่ cache ไว้ ถ้าไม่พบ = ERROR
2. ห้ามแก้ `data/Music_MasterData.json` และห้ามแก้ไฟล์ใดนอก `tools/expansion/` กับ `data/expansion/`
3. เพลงที่หา 3 ท่อนไม่ครบ **ห้ามเติม/ก๊อปจากระดับอื่น** ปล่อยไว้ใน `music_incomplete.json`
4. ข้อมูลเมตา (ปี, ชื่อศิลปิน, ภาษา) ใช้ค่าจาก iTunes; ถ้าไม่แน่ใจ **ข้ามเพลงนั้น** ดีกว่าเดา
5. ห้ามถามผู้ใช้ระหว่างทาง ตัดสินใจเองตามกฎนี้ แล้วสรุปท้ายงาน

## ไฟล์ที่เตรียมไว้แล้ว (อ่านก่อนเริ่ม)

- `tools/expansion/lyric_sections.py` — ตัดเนื้อเพลงเป็น 3 ท่อนไม่ซ้ำ (ห้ามแก้ logic ถ้าไม่จำเป็น; ถ้าแก้ต้องรายงาน)
- `tools/expansion/fetch_music_expansion.py` — โหมด `new` (ดึงเพลงใหม่) และ `backfill` (เติมท่อนให้ 593 เพลงเดิม)
- `tools/expansion/validate_music_expansion.py` — ตัวตรวจก่อนส่งมอบ
- `tools/expansion/artists_seed.tsv` — รายชื่อศิลปินตั้งต้น (**ต้องขยายเป็นอย่างน้อย 250 ศิลปิน**)
- สกีมาเพลงเดิม: ดู `data/Music_MasterData.json` (1 รายการ = 1 เพลง)

## ขั้นตอน

### 1) Backfill เพลงเดิม (593 เพลง)
```bash
python tools/expansion/fetch_music_expansion.py backfill
```
ผลลัพธ์: `data/expansion/music_sections_backfill.json` (key = `track_id`, value = `{easy, medium, hard}`)
รายงานจำนวนเพลงที่ได้ครบ 3 ท่อน / 2 ท่อน / ไม่มีเนื้อ

### 2) ขยายรายชื่อศิลปิน `tools/expansion/artists_seed.tsv`
แก้ไฟล์นี้ (คั่นด้วย TAB, มี header) เป็น **อย่างน้อย 250 ศิลปิน** กระจายตามนี้:

- `genre` ต้องเป็นหนึ่งใน: `thai-rock, indy, t-pop, isan, luk-thung, phua-cheewit, hip-hop, rock, k-pop, western`
- `artist_type`: `solo | band | duo | group` — `vocal_gender`: `male-vocal | female-vocal | mixed`
- `language`: `th | en | kr`
- เป้าหมายกระจาย: ไทยทุกยุค (80s/90s/2000s/2010s/2020s) อย่างน้อยยุคละ 25 ศิลปิน, ลูกทุ่ง/อีสาน/เพื่อชีวิต รวม ≥ 40, ฮิปฮอปไทย ≥ 25, K-Pop ≥ 25, สากล ≥ 30
- เลือกเฉพาะศิลปินที่มีเพลงดังจริงและขายบน iTunes/Apple Music ไทย
- ศิลปินที่ชื่อบน iTunes เป็นอักษรไทยหรือสะกดต่าง ให้ใส่คอลัมน์ `itunes_name` (ตัวสะกดตามที่ iTunes แสดง)
  — ทดสอบด้วย `python tools/expansion/fetch_music_expansion.py new --max-artists 5` ก่อนรันเต็ม
- ศิลปินที่มีใน Music_MasterData อยู่แล้วใส่ซ้ำได้ (สคริปต์ข้ามเพลงซ้ำให้เอง) และควรใส่ถ้าอยากได้เพลงเพิ่มของศิลปินนั้น

### 3) ดึงเพลงใหม่
```bash
python tools/expansion/fetch_music_expansion.py new --limit-per-artist 40
```
- iTunes จำกัด ~20 คำขอ/นาที สคริปต์หน่วงเวลาและ resume จาก cache ให้เอง รันซ้ำได้ ถ้าหลุดให้รันคำสั่งเดิมต่อ
- ผลลัพธ์: `data/expansion/music_candidates.json` (ครบ 3 ท่อน) และ `data/expansion/music_incomplete.json` (ไม่ครบ)
- **เป้าหมาย: เพลงใหม่ที่ครบ 3 ท่อน ≥ 600 เพลง** ถ้าได้น้อยกว่า ให้เพิ่มศิลปินใน seed แล้วรันซ้ำ จนกว่าจะถึงเป้าหรือไม่มีศิลปินที่เหมาะเหลือ

### 4) เติมข้อมูลที่ต้องใช้วิจารณญาณใน `music_candidates.json` (แก้ในไฟล์ได้เฉพาะ 2 ฟิลด์นี้)

- `fame_tier`: `mega-hit` = คนทั่วไปรู้จัก/ติดชาร์ตใหญ่/ไวรัล, `popular` = แฟนเพลงรู้จัก. ประเมินจากความรู้ที่ตรวจสอบได้ ไม่แน่ใจให้ `popular`
- `translated_lyrics`: แปลเนื้อ **เฉพาะท่อน easy** (ไทย→อังกฤษ, อังกฤษ→ไทย; เพลงเกาหลี `kr` ปล่อยว่าง)
  - แปลตรงตัว **1 บรรทัดต้นฉบับ = 1 บรรทัดแปล** (จำนวนบรรทัดต้องเท่ากับ `lyric_sections.easy.lines`) คั่นด้วย `\n`
  - ห้ามใส่ชื่อเพลงเป็นภาษาที่เปิดเผยคำตอบถ้าไม่จำเป็น แปลเนื้อตามจริง ไม่สร้างสรรค์เพิ่ม

### 5) ตรวจสอบ
```bash
python tools/expansion/validate_music_expansion.py data/expansion/music_candidates.json --check-urls
```
ต้องได้ `errors=0` แก้ข้อมูล/รันซ้ำจนผ่าน (ห้ามปิด/ข้ามเช็คใน validator) เพลงที่ URL เสียหรือ validator ไม่ผ่านและแก้ไม่ได้ ให้ตัดออกจากไฟล์

### 6) ส่งมอบ
ไฟล์ที่ต้องมี:
- `data/expansion/music_candidates.json`
- `data/expansion/music_incomplete.json`
- `data/expansion/music_sections_backfill.json`
- `tools/expansion/artists_seed.tsv` (ฉบับขยาย)
- `tools/expansion/cache/` (อย่าลบ — ใช้ตรวจสอบเนื้อเพลงภายหลัง)

รายงานสรุปเป็นข้อความ (ตัวเลขจริงจากผลรัน ห้ามประมาณ):
1. backfill: ครบ 3 / 2 ท่อน / ไม่มีเนื้อ กี่เพลง
2. เพลงใหม่ครบ 3 ท่อนกี่เพลง, ไม่ครบกี่เพลง, แยกตาม `genre` และ `era_tag`
3. จำนวนศิลปินใน seed / ที่ได้เพลงอย่างน้อย 1 เพลง
4. ผล validator ล่าสุด (วางผลลัพธ์ดิบ)
5. สิ่งที่ทำไม่ได้หรือแก้ไขจากที่กำหนดไว้ (ถ้ามี)

## สกีมา 1 เพลงใน `music_candidates.json` (สคริปต์สร้างให้ ห้ามเปลี่ยนชื่อฟิลด์)

```json
{
  "track_id": "itunes_123456",
  "artist": "Bodyslam", "title": "ชื่อเพลง", "raw_title": "ชื่อเพลงจาก iTunes",
  "release_year": 2018, "era_tag": "2010s",
  "fame_tier": "mega-hit | popular",
  "genre": "thai-rock", "artist_type": "band", "vocal_gender": "male-vocal", "language": "th",
  "audio_preview_url": "https://audio-ssl.itunes.apple.com/...m4a",
  "cover_image_url": "https://is1-ssl.mzstatic.com/.../600x600bb.jpg",
  "lyrics_source": "lrclib", "is_verified": true,
  "lyrics_hook": "บรรทัด easy คั่นด้วย \\n",
  "translated_lyrics": "แปลทีละบรรทัด คั่นด้วย \\n",
  "lyric_sections": {
    "easy":   {"label": "chorus", "lines": ["...", "..."]},
    "medium": {"label": "verse",  "lines": ["...", "..."]},
    "hard":   {"label": "bridge", "lines": ["...", "..."]}
  },
  "lyrics_cache_key": "ใช้ตรวจเนื้อ ห้ามลบ"
}
```
