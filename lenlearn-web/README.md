# LenLearn Web

เว็บเกมความรู้ 8 หมวด อ่านข้อมูลจาก `../data` ตาม `GAME_DESIGN_AND_HANDOVER.md`
แผนและภาพร่างอยู่ที่ `../docs/web-plan.html`

## รัน

```bash
npm install
npm run data       # สร้าง public/data/*.json จาก ../data
npm run previews   # ดาวน์โหลดเพลงมาเป็น mp3 ใน public/audio/previews (ประมาณ 10 นาที)
npm run karaoke    # สร้างไฟล์ดนตรีลดเสียงร้อง ใน public/audio/karaoke
npm run mv         # ตรวจลิงก์ MV จาก ../data/mv_ids.csv ด้วย YouTube oEmbed สร้าง public/data/mv.json
npm run dance      # ตรวจลิงก์คลิปท่าเต้น K-Pop ด้วย YouTube oEmbed สร้าง public/data/dance.json
npm run build
npm start          # http://localhost:3100
```

ใน PowerShell ให้ใช้ `npm.cmd` แทน `npm` ถ้าเจอข้อความว่า running scripts is disabled
`public/audio` อยู่ใน .gitignore (ประมาณ 250 MB) ย้ายเครื่องแล้วต้องรัน `previews` กับ `karaoke` ใหม่

## สถานะ

เล่นได้ครบ 33 เกมในเอกสาร และเพิ่ม Border Chain โลก อีก 1 เกม (รวม 34)

- ภูมิศาสตร์: Flag Master, Hint & Distance, World Landmark, Border Chain (2 หมวด: จังหวัดไทย / ประเทศทั่วโลก), Target Radar (2 หมวด: สถานที่ในไทยบนแผนที่จังหวัด / สถานที่ทั่วโลกบนแผนที่โลก ซูมและเลื่อนได้)
- รถไฟฟ้า: Next Station, Landmark to Station, Metro Connect (ลากต่อราง)
- เพลง: ทายเพลงธรรมดา, Distorted, ทายเพลงย้อนหลัง, Karaoke Mode, Music Wordle, Mashup Chaos, Deadpan TTS, Cross-Translate, Odd One Out, ทาย MV (กำลังรวบรวม MV), ทายท่าเต้น K-Pop (กำลังรวบรวมคลิปท่าเต้น)
- โลโก้: Full Logo (เฉพาะแบรนด์ที่คัดไว้), Logo Snippet, Color Master, Color Palette
- เปิดภาพทายคำ: Picture Reveal (จิ๊กซอว์ ภาพเบลอ ซูมถอย)
- อังกฤษ: Hangman, Spelling Bee, Anagram, Visual Vocab, Translate Rush, Synonym Strike, Grammar Matrix, Error Hunter, Echo Dictation, Audio Scramble, Fill in the Sound
- Phonetic Decoder

## ระดับความยากของเกมเพลง

เกมเพลงมีตัวกรอง "ระดับความยาก" ง่าย/กลาง/ยาก ถ้าไม่เลือก ระบบกำหนดตามความดังของเพลง (mega-hit = ง่าย, popular = กลาง, ที่เหลือ = ยาก)

| ระดับ | ทายเพลง / Karaoke / Mashup | Distorted | เนื้อเพลง (Cross-Translate, Deadpan) | Music Wordle |
|---|---|---|---|---|
| ง่าย | ฟังเต็ม 30 วินาที (ท่อนฮุก) | บิด 1.25 / 0.8 เท่า | ท่อนฮุกเต็ม | ทายได้ 6 ครั้ง |
| กลาง | ฟัง 10 วินาที เริ่มวินาทีที่ 6 | บิด 1.5 / 0.65 เท่า และเล่นย้อนหลังบางข้อ | 2 บรรทัดแรก | 5 ครั้ง |
| ยาก | ฟังแค่ 3.5 วินาที จากตำแหน่งสุ่ม | บิด 1.8 / 0.5 เท่า เล่นย้อนหลังบ่อยขึ้น | 1 บรรทัด | 4 ครั้ง |

คลิปตัวอย่างจาก iTunes ยาว 30 วินาทีและมักเริ่มที่ท่อนฮุก แต่ข้อมูลไม่ได้ระบุตำแหน่งท่อนฮุกจริง ระดับกลางและยากจึงสุ่มช่วงเวลาแทน

## ข้อจำกัดที่ยังมี

- **Karaoke** ใช้ Demucs (htdemucs) แยกเสียงร้องออก รันด้วย `node scripts/build-karaoke-demucs.mjs` (ต้องมี Python 3.12 กับ torch cpu และ demucs ติดตั้งไว้ ใช้เวลารวมประมาณ 9 วินาทีต่อเพลงบน i9-13900HX (ประมาณ 1.5 ชั่วโมงสำหรับ 578 เพลง) เมื่อรัน 3 ตัวพร้อมกันด้วย `SHARD=0/3`, `1/3`, `2/3`) เพลงที่ Demucs ยังไม่ถึงคิวใช้ไฟล์ center-cut จาก `npm run karaoke` ไปก่อน
- **Picture Reveal** มี 157 ข้อ ใน 7 หมวด รูปค้นจาก Wikimedia Commons ด้วย `scripts/fetch-images*.mjs` แล้วคัดเองทีละรูป รูปที่ไม่ตรงถูกตัดออก ข้อที่หารูปไม่ได้ไม่ถูกใช้ (อนิเมะและภาพยนตร์ส่วนใหญ่เป็นรูปคอสเพลย์หรืองานอีเวนต์)
- **Landmark to Station** มีรูป 51 จาก 64 ที่ ที่เหลือแสดงชื่อสถานที่กับประเภทแทนรูป
- **Full Logo** ใช้ 16 แบรนด์ที่ไฟล์โลโก้ไม่มีตัวอักษรชื่อแบรนด์ (ดูด้วยตาจากภาพรวมโลโก้ทั้งหมด) โลโก้ 23 แบรนด์ลิงก์เสียจึงไม่ถูกใช้ในเกมที่ต้องแสดงรูป
- **Border Chain โลก** ใช้ประเทศที่มีพรมแดนทางบกและอยู่ในแผนที่ 110m (174 ประเทศ ประเทศเล็กๆ บางแห่งไม่มีในแผนที่)
- **Target Radar** ใช้แลนด์มาร์กโลก 85 แห่ง
- **Deadpan TTS** ใช้เสียงอ่านของ Google ก่อน (อ่านไทยได้ทุกเครื่อง) ถ้าเข้าไม่ได้จะใช้เสียงของเครื่อง
- **Mashup** ใบ้ระดับ 2 แยกเพลง 1 ไว้ลำโพงซ้ายและเพลง 2 ไว้ลำโพงขวา (ต้องมีไฟล์ใน public/audio/previews ใส่หูฟังจะชัดสุด)
- รูปและโลโก้ที่โหลดจาก Wikimedia อาจโหลดช้าหรือไม่ขึ้นถ้าเรียกถี่เกินไป เกมจะขึ้นข้อความให้กดข้าม

## ที่ยังไม่ได้ทำ

- ยังไม่มี Supabase: คะแนนสูงสุดและเกมล่าสุดเก็บใน localStorage (ไม่มีอันดับรวมตามที่ตกลง) ส่วน Token มีเซิร์ฟเวอร์กันโกงของตัวเอง ดูหัวข้อ Token ด้านล่าง
- Duel ไม่แจก Token แต่ถ้าคะแนนเท่ากันมีปุ่มดวลต่อทีละข้อ (Sudden Death)
- ใช้ CSS เขียนเอง ไม่ใช้ Tailwind และไม่มีหน้ารายละเอียดเกมแยก (ใช้ bottom sheet ตั้งค่าแทน)

## Token และการกันโกง

คะแนนแปลงเป็น Token ที่เซิร์ฟเวอร์ (10 คะแนน = 1 Token) เฉพาะโหมด Solo ไม่มีอันดับ

1. เริ่มแมตช์: `POST /api/match/start` ออก match_token ที่ลงนามด้วย HMAC (เกม จำนวนข้อ เวลาเริ่ม รหัสใช้ครั้งเดียว)
2. จบแมตช์: `POST /api/match/claim` ตรวจลายเซ็น วันหมดอายุ (3 ชั่วโมง) คะแนนต้องไม่เกินจำนวนข้อ × 10 เวลาต้องไม่เร็วกว่า 3 วินาทีต่อข้อ และรหัสต้องยังไม่เคยใช้
3. กระเป๋า Token อยู่ใน cookie ที่ลงนามและเป็น httpOnly แก้จากเบราว์เซอร์หรือ localStorage ไม่ได้
4. เพดาน Token ต่อวัน 300 (ตั้งด้วย `LL_DAILY_CAP`) จำกัดการรับถี่ไม่เกิน 12 ครั้งต่อนาที และโบนัสชาเลนจ์รับได้วันละครั้งตามวันเวลาไทย

ตั้ง `LL_SECRET` เป็นสตริงสุ่มยาวๆ ในไฟล์ `.env` (ดู `.env.example`) ถ้าไม่ตั้ง ระบบสร้างคีย์เก็บไว้ที่ `.data/secret.key` และรหัสแมตช์ที่ใช้แล้วเก็บที่ `.data/used-matches.json` (ทั้งโฟลเดอร์อยู่ใน .gitignore)

**ข้อจำกัดที่ต้องรู้:** เซิร์ฟเวอร์ไม่เห็นคำตอบ เพราะเกมสร้างโจทย์และตรวจคำตอบในเบราว์เซอร์ คนที่ตั้งใจโกงยังส่งคะแนนเต็มได้ถ้าหน่วงเวลาให้นานพอ สิ่งที่กันได้คือแก้ยอด Token ตรงๆ ส่งคะแนนเกิน ส่งซ้ำ และปั๊มถี่ๆ การให้เซิร์ฟเวอร์ออกโจทย์และตรวจเองต้องมีฐานข้อมูล (Supabase) และเขียนระบบใหม่ การเปลี่ยนเครื่องหรือล้าง cookie จะได้กระเป๋าใหม่ เพราะยังไม่มีบัญชีผู้ใช้

## ข้อมูล

`npm run data` สร้างข้อมูลจาก ../data (โฟลเดอร์ data ของ repo นี้) แล้วตัดรายการที่ลิงก์ 404/400 ตาม `scripts/dead-links.json` ถ้าจะตรวจลิงก์ใหม่ ให้ลบไฟล์นั้น รัน `npm run data` แล้วรัน `node scripts/audit-links.mjs` และ `npm run data` อีกครั้ง
รูปที่ซ่อมแล้วอยู่ใน `scripts/image-final.json` แผนที่สร้างด้วย `node scripts/build-maps.mjs`

## โครงสร้าง

- `src/lib/games.ts`, `src/lib/games-extra.ts` ทะเบียนเกมทั้งหมด (config ต่อเกม: ตัวกรอง, ตัวสร้างโจทย์, คำใบ้)
- `src/components/play/Runner.tsx` Game Shell: เวลา คะแนน 10/7/4 คำใบ้ ข้าม เฉลย Duel Sudden Death
- `src/components/play/inputs.tsx` วิธีตอบ: ค้นหา พิมพ์สด ช้อยส์ Hangman แตะตัวอักษร เรียงบล็อก
- `src/components/play/boards.tsx` แผนที่ Border Chain, Target Radar, Metro Connect, Wordle, Picture Reveal
- `src/lib/audio.ts` เสียงทั้งหมด (ล้างทุกครั้งที่เปลี่ยนข้อ) รวมเล่นย้อนกลับและแยกซ้ายขวาด้วย WebAudio
