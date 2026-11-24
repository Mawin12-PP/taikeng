# Party Cards Image Pipeline

สคริปต์จัดการรูปภาพการ์ดบอร์ดเกมปาร์ตี้จากไฟล์ `docs/party-cards.xlsx` สามารถรันซ้ำได้ตลอดเวลา (ข้ามไฟล์ที่อัปเดตแล้วอัตโนมัติ และไม่ลบรูปต้นฉบับ)

## การติดตั้งไลบรารีที่ต้องใช้

```bash
python -m pip install -r tools/party_cards/requirements.txt
```

## โครงสร้างโฟลเดอร์

- `assets/party-cards/raw/<รหัสเกม>/` — วางรูปต้นฉบับที่เจนมาที่นี่ (`.png`, `.jpg`, `.jpeg`, `.webp`) ชื่อไฟล์ขอแค่มีรหัสการ์ดอยู่ตรงไหนก็ได้ เช่น `ON-02.png`, `on_3 final.jpg`
- `assets/party-cards/cutout/<รหัสเกม>/<id>.png` — รูปตัดพื้นหลังโปร่งใส (PNG) สร้างในเครื่องด้วย `rembg`
- `assets/party-cards/print/<รหัสเกม>/<id>.png` — รูปพร้อมพิมพ์ขนาด `825x1125` px (2.75x3.75 นิ้ว ที่ 300 dpi รวม bleed)
- `assets/party-cards/report.md` — รายงานสถานะการ์ดครบทุกใบ พร้อมรายชื่อไฟล์ที่ขาด ซ้ำ หรือจับคู่ไม่ได้
- `taikeng-web/public/party/cards/<รหัสเกมตัวเล็ก>/<id>.webp` — รูปสำหรับเว็บแอป กว้าง 600 px (WebP quality 82)
- `docs/party-cards-prompts/` — ไฟล์ `all.csv` (UTF-8 BOM) และ `<รหัสเกม>.txt` สำหรับก๊อปปี้ไปเจนรูป
- `docs/party-cards-figma.csv` — ไฟล์ CSV (UTF-8 BOM) สำหรับซิงก์ข้อมูลและรูปเข้า Figma

## คำสั่งใช้งาน

```bash
python tools/party_cards/cards.py <command> [--raw <folder>]
```

- `prompts` — สร้าง `docs/party-cards-prompts/all.csv` และไฟล์ `<รหัสเกม>.txt` แยกตามเกม เฉพาะการ์ดที่ต้องใช้ภาพ AI (บทบาท เวท กองกลาง การ์ดผู้เล่น) prompt สั่งวาดแค่ตัวละคร ไม่มีตัวหนังสือ ไม่มีกรอบ
- `ingest` — สแกนโฟลเดอร์ `raw/` เพื่อจับคู่ไฟล์กับรหัสการ์ด (ถ้าซ้ำหลายไฟล์จะใช้ไฟล์ใหม่สุด)
- `cutout` — ตัดพื้นหลังรูปจาก `raw/` ด้วย `rembg` (`isnet-general-use`) แบบออฟไลน์ แล้วบันทึกที่ `cutout/`
- `print` — วาดการ์ดเต็มใบ `825x1125` ลง `print/` ด้วย `render.py`: กรอบสีตามฝั่ง ชื่อการ์ด สกิล ชื่อเกม และภาพจาก `raw/` ใช้ Edge/Chrome แบบ headless เพราะ Pillow วางสระไทยไม่ถูก การ์ดคำแนะนำ ด้านหลัง และโทเค็นวาดจากโค้ดล้วน การ์ดที่ต้องใช้ภาพจะข้ามจนกว่าจะมีไฟล์ใน `raw/` (`--placeholder` วาดทุกใบโดยใส่กล่องลายแทนภาพ, `--force` วาดใหม่ทั้งหมด)
- `web` — แปลงรูปจาก `print/` เป็น `.webp` กว้าง 600 px ลง `taikeng-web/public/party/cards/`
- `link` — เขียนพาธของไฟล์ `print/` ลงคอลัมน์ N (`ลิงก์รูป`) ใน `docs/party-cards.xlsx` (สำรองไฟล์เป็น `docs/party-cards.backup.xlsx` อัตโนมัติก่อนเขียนครั้งแรก)
- `figma` — สร้าง `docs/party-cards-figma.csv` พร้อมพาธเต็มของรูป `print/`
- `report` — สร้าง `assets/party-cards/report.md` และแสดงสรุปบนหน้าจอ
- `all` — รันทุกขั้นตอนเรียงตามลำดับ (`prompts` -> `ingest` -> `cutout` -> `print` -> `web` -> `link` -> `figma` -> `report`)
- `--raw <folder>` — ออปชันเสริมสำหรับชี้โฟลเดอร์รูปดิบชั่วคราวแทน `assets/party-cards/raw/`

## เจนรูปฟรีแบบ Batch ด้วย Google Colab

- เปิดไฟล์ `tools/party_cards/colab_generate_cards.ipynb` บน Google Colab (เลือก `T4 GPU`) แล้วอัปโหลด `docs/party-cards-prompts/all.csv` เพื่อเจนรูปทีเดียวทั้งชุดและดาวน์โหลด `party_cards_raw.zip` มาแตกใส่ `assets/party-cards/raw/`
