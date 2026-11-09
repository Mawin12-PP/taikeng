# Prompt สำหรับ Antigravity — ขยายฐานข้อมูล โลโก้ / สถานที่ / ทายภาพ

> คัดลอกทั้งไฟล์ไปวางใน Antigravity (Agent mode) โดยเปิดโฟลเดอร์รากโปรเจกต์ `Trivia game`
> ต้องมี Python 3.10+ และอินเทอร์เน็ต (Wikipedia / Wikidata / Wikimedia Commons ฟรี ไม่ต้องมี key)
> งานเพลงอยู่อีกไฟล์: `tools/expansion/ANTIGRAVITY_PROMPT.md` (ทำแยกกันได้)

## บทบาทและปัญหาที่ต้องหลีกเลี่ยง

คุณคือ data engineer เกมทายภาพ/โลโก้/สถานที่ ข้อมูลเก่ามีปัญหาจริง: ลิงก์ภาพตายจำนวนมาก และบางข้อ **ภาพไม่ตรงกับคำตอบ**
(เช่น "โดราเอมอน" ชี้ไปรูปท่าเรือฮ่องกง) ดังนั้นชุดนี้ใช้ภาพจาก Wikidata ของตัว entity เองเท่านั้น
(P18 = รูปถ่าย, P154 = โลโก้) **ห้ามหารูปจากการค้นหา ห้ามเดา ห้ามหยิบรูปที่คิดว่า "น่าจะใช่"**
entity ที่ไม่มีรูปบน Wikidata สคริปต์จะข้ามเอง (บันทึกเหตุผลใน `*_skipped.json`) — ให้หา entity อื่นมาแทน

## กฎเหล็ก

1. ห้ามแก้ `data/*_MasterData.json` และไฟล์ใดนอก `tools/expansion/` กับ `data/expansion/`
2. ห้ามแก้ logic ของ `fetch_wikidata_expansion.py` / `validate_media_expansion.py` เพื่อให้ผ่าน (ถ้าพบบั๊กให้รายงาน)
3. ข้อความที่ต้องเขียนเอง (`hint`, `clue`) เขียนจาก `source_extract_th` / `source_extract_en` ที่ให้มาเท่านั้น — ห้ามใส่ข้อเท็จจริงที่ไม่อยู่ในนั้น
4. `hint`/`clue` **ห้ามมีชื่อคำตอบ ชื่ออื่น หรือ alias ใดๆ** ปรากฏอยู่ (ตัวตรวจจะจับ)
5. ห้ามถามผู้ใช้ระหว่างทาง ตัดสินใจเองตามกฎ แล้วรายงานตอนจบ
6. ตัวเลขในรายงานต้องมาจากผลรันจริง ห้ามประมาณ

## ไฟล์ที่เตรียมไว้

- `tools/expansion/fetch_wikidata_expansion.py` — โหมด `logos | pictures | places`
- `tools/expansion/validate_media_expansion.py` — ตัวตรวจ (`logo | picture | place`, ใช้ `--check-urls` ตอนส่งมอบ)
- `tools/expansion/seeds/{logos,pictures,places}.tsv` — ตัวอย่างรูปแบบ seed (**ลบแถวตัวอย่างแล้วเขียนใหม่**)
- Seed คือ TAB-separated มี header คอลัมน์แรก `title` = **ชื่อบทความ English Wikipedia แบบตรงตัว** (เช่น `Pad thai`, `Parasite (2019 film)`)
  ถ้าไม่แน่ใจชื่อบทความ ให้ตรวจที่ `https://en.wikipedia.org/wiki/<ชื่อ>` ก่อน (ห้ามใช้หน้า disambiguation)

## งาน A — โลโก้ (เป้าหมาย ≥ 250 แบรนด์ใหม่)

`seeds/logos.tsv` คอลัมน์: `title<TAB>category`
- category ใช้ชุดเดิม: `Tech, F&B, Fashion, Automotive, Retail, Entertainment, Airlines, Logistics, Bank, Finance, Telecommunications, Toys, FMCG, Energy, Conglomerate, Transport, Aerospace, Insurance` (เพิ่มหมวดใหม่ได้ถ้าจำเป็น เช่น `Beauty`, `Hotel`, `Gaming`, `Streaming`, `Healthcare`)
- ครอบคลุม: แบรนด์ไทยที่คนรู้จัก (ธนาคาร, เครือซีพี/เซ็นทรัล, เครื่องดื่ม/ขนม, ค่ายมือถือ, สายการบิน, ร้านสะดวกซื้อ, ห้าง) ≥ 80, แบรนด์โลก ≥ 170
- รัน: `python tools/expansion/fetch_wikidata_expansion.py logos --seed tools/expansion/seeds/logos.tsv`
- ผลลัพธ์ `data/expansion/logo_candidates.json` — สคริปต์ดึงสีหลักจาก SVG ให้ แต่ **`zoom_config` เป็นค่า default (zoom 2.8, กลางภาพ)**
  - ให้คุณเปิดดูโลโก้ผ่าน `logo_url` (หรือ render SVG) ทีละแบรนด์ แล้วปรับ `zoom_config` ให้ซูมไปที่ส่วนที่เป็นเอกลักษณ์ของโลโก้ (`zoom_level` 2–4, `focus_x/focus_y` 0–100 เป็น % ของภาพ) แล้วลบฟิลด์ `zoom_needs_review`
  - ถ้า `color_palette` ว่างหรือสีผิดชัดเจน (เช่น ได้สีเทาทั้งที่โลโก้สีฟ้า) แก้เป็นสี CI จริงของแบรนด์ที่ตรวจสอบได้ และตั้ง `is_color_playable` ตามกติกา: เล่นได้เมื่อมีอย่างน้อย 1 สีที่ไม่ใช่ขาว/ดำ/เทา

## งาน B — สถานที่ (เป้าหมาย ≥ 120 แห่งใหม่)

`seeds/places.tsv` คอลัมน์: `title<TAB>kind` โดย kind = `thai` (สถานที่ท่องเที่ยวไทย) หรือ `world` (แลนด์มาร์กโลก)
- ไทย ≥ 70 แห่ง กระจายหลายจังหวัด/ภูมิภาค (วัด อุทยาน ภูเขา เกาะ น้ำตก ตลาด สะพาน) — สคริปต์หาจังหวัดจาก Wikidata ให้เอง ถ้าไม่พบจะข้าม
- โลก ≥ 50 แห่ง กระจายทุกทวีป (ประเทศต้องมีอยู่ใน 250 ประเทศของ master ไม่งั้นสคริปต์ข้าม)
- รัน: `python tools/expansion/fetch_wikidata_expansion.py places --seed tools/expansion/seeds/places.tsv`
- ผลลัพธ์ `data/expansion/place_candidates.json` — **ต้องเติม `hints.clue` ทุกแห่งที่เป็น `thai_landmark`**: ภาษาไทย 1 ประโยค 20–120 ตัวอักษร
  บอกลักษณะเด่น/ประวัติ จาก `source_extract_en` โดยไม่เอ่ยชื่อสถานที่ (ไทยหรืออังกฤษ) และไม่เอ่ยจังหวัดถ้าจังหวัดอยู่ในชื่อสถานที่
- ถ้า `name_en` ยาวผิดปกติ (ชื่อทางการ) ให้ย่อเป็นชื่อที่คนใช้จริงได้ แต่ต้องคงความหมาย ห้ามเปลี่ยน `name_th`, พิกัด, หรือ `wikidata_qid`

## งาน C — ทายภาพ Picture Reveal (เป้าหมายหมวดละ ≥ 40 ข้อใหม่ รวม ≥ 280)

`seeds/pictures.tsv` คอลัมน์: `title<TAB>category` โดย category เป็นหนึ่งใน 7 ค่านี้เท่านั้น:
`Anime & Manga`, `K-Pop & T-Pop Idols`, `Thai Celebs & Artists`, `Movies & Series`, `Food & Snacks`, `Animals & Viral Creatures`, `Everyday Items`
- **เลือก entity ที่น่าจะมีรูปถ่ายบน Wikidata/Commons**: อาหาร สัตว์ ของใช้ สถานที่-สิ่งของ ทำได้ดีมาก; ตัวการ์ตูน/ภาพยนตร์ส่วนใหญ่ไม่มีรูปฟรี (จะถูกข้าม)
  — หมวด Anime/Movies ให้เลือกสิ่งที่มีรูปจริง เช่น ของที่ระลึก/คอสเพลย์/สถานที่ถ่ายทำ/ฟิกเกอร์ที่มีบน Commons ถ้าอัตราข้ามสูงมาก ให้เพิ่ม seed แล้วรันซ้ำ
  — Thai Celebs / Idols: ตรวจว่า entity เป็นบุคคลที่มีชื่อเสียงและมีรูปบน Commons ใช้ได้เฉพาะรูปที่ Wikidata ระบุเป็นของบุคคลนั้น
- รัน: `python tools/expansion/fetch_wikidata_expansion.py pictures --seed tools/expansion/seeds/pictures.tsv`
- ผลลัพธ์ `data/expansion/picture_candidates.json` — **ต้องเติม `hint` ทุกข้อ**: ภาษาไทย 1 ประโยค 20–140 ตัวอักษร เป็นคำใบ้เชิงลักษณะที่ไม่เฉลย
  จาก `source_extract_th/en` ห้ามมีชื่อตอบ/alias
- ถ้า `needs_thai_name = true` ให้เขียนชื่อไทยที่ใช้จริงเฉพาะเมื่อมั่นใจ 100% (ตรวจจาก th.wikipedia) แล้วแก้ `answer_name` เป็น `ชื่อไทย (English)` และเติม alias ไทยที่คนมักพิมพ์ ไม่แน่ใจ → ลบข้อนั้นทิ้ง
- ตรวจ `accept_aliases` ว่ามีรูปที่ผู้เล่นพิมพ์จริงๆ (ไทย/อังกฤษ/ชื่อเล่น) ตัดตัวที่กำกวมหรือไปตรงกับ entity อื่นออก

## ตรวจและส่งมอบ

```bash
python tools/expansion/validate_media_expansion.py logo    --check-urls
python tools/expansion/validate_media_expansion.py picture --check-urls
python tools/expansion/validate_media_expansion.py place   --check-urls
```
ทั้งสามต้อง `errors=0` ข้อไหนแก้ไม่ได้ให้ลบออกจากไฟล์ (ห้ามผ่อนเกณฑ์) แล้วรายงาน

ไฟล์ที่ต้องส่ง: `data/expansion/{logo,picture,place}_candidates.json`, `*_skipped.json`, `tools/expansion/seeds/*.tsv` (ฉบับจริง), `tools/expansion/cache/`

รายงานตอนจบ (ตัวเลขจริง): จำนวนที่ได้/ที่ข้ามต่อหมวด + เหตุผลที่ข้ามมากที่สุด 3 อันดับ, จำนวนต่อ category/ภูมิภาค,
ผล validator ดิบ 3 ชุด, รายการที่คุณแก้ `zoom_config`/`hint`/`clue`/ชื่อไทยด้วยมือ (จำนวน), ปัญหาที่พบในสคริปต์
