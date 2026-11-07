# 🗄️ Database & Cloud Ingestion Pipeline

โฟลเดอร์นี้ประกอบด้วยคำสั่ง DDL Schema สำหรับ Supabase (PostgreSQL) และสคริปต์ Batch Ingestion อัตโนมัติ

---

## 📄 ไฟล์ในโฟลเดอร์

### 1. `schema.sql`
DDL สร้างตารางทั้งหมด 11 ตาราง รองรับทุกหมวดเกมในระบบ:
1. `geo_locations`: ฐานข้อมูลภูมิศาสตร์ (จังหวัด, ประเทศ, สถานที่ท่องเที่ยว)
2. `transit_stations`: ฐานข้อมูลรถไฟฟ้า 10 สาย กทม.
3. `music_tracks`: ฐานข้อมูลเพลง 900 เพลง พร้อมท่อนฮุกและไลน์แยกเสียง
4. `phonetic_vocabulary`: ฐานข้อมูลเสียงอ่านคำศัพท์ 52 ประเทศ
5. `logo_trivia`: ฐานข้อมูลทายแบรนด์ 163 แบรนด์
6. `picture_reveal`: ฐานข้อมูลเปิดภาพทายคำ 210 ข้อ
7. `english_proficiency`: ฐานข้อมูลข้อสอบฝึกภาษาอังกฤษ 80 ข้อ
8. `wordgame_vocabulary`: ฐานข้อมูลคำศัพท์ 530 คำ (Hangman, Spelling Bee, Anagram)
9. ฟังก์ชันคำนวณระยะทาง `calculate_haversine_distance_km`
10. วิว `vw_landmark_to_station_quiz`

### 2. `ingest_supabase.py`
สคริปต์ Python สำหรับทำ Batch Upsert นำเข้าข้อมูลทั้ง 8 ชุดจากโฟลเดอร์ `data/` เข้าสู่ตารางบน Supabase อัตโนมัติ

```bash
# การใช้งาน:
export SUPABASE_URL="https://your-project.supabase.co"
export SUPABASE_SERVICE_ROLE_KEY="your-service-role-key"
python3 database/ingest_supabase.py
```
