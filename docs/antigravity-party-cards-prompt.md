# Prompt for Antigravity: card image pipeline

Copy everything below the line into Antigravity. It runs at the project root `C:\file collector\code\Trivia game`.

---

You are working in the repository at `C:\file collector\code\Trivia game` (Windows, Python 3 available). Build a small, re-runnable Python pipeline for the party board game card images. Put all scripts in `tools/party_cards/`. Do not run `git commit` or `git push`.

## Source of truth

- Workbook: `docs/party-cards.xlsx`, sheet `การ์ดทั้งหมด`, header in row 1, one row per image.
- Columns: `id` (A, e.g. `ON-02`), `รหัสเกม` (B: CN, HC, ON, WW, BR, IN, WL, CP, AV), `เกม` (C, formula), `ประเภทการ์ด` (D), `ชื่อบนการ์ด` (E), `ชื่อต้นฉบับ` (F), `ฝั่ง` (G), `สีขอบ` (H, formula looking up sheet `ฝั่งและสีขอบ`), `คำอธิบายสกิล` (I), `จำนวนใบ` (J), `ตัวละคร + ท่าทาง + ไอเทม (EN)` (K), `สีพื้นหลัง (EN)` (L), `Prompt` (M, formula), `ลิงก์รูป` (N), `หมายเหตุ` (O).
- Columns C, H and M are formulas with no cached values. Do not read them as values. Rebuild them in Python instead:
  - border color = look up G in sheet `ฝั่งและสีขอบ` (A = side, B = hex)
  - game name = look up B in sheet `เกม` (A = code, B = Thai name)
  - prompt = `3D claymorphic board game card design, flat front-facing full-bleed card, matte soft clay texture, cute chibi {K}, {L} background, soft studio lighting, rounded thick border, bold rounded Thai text "{E}" at the bottom, playful dark fantasy toy aesthetic, clean composition`
- Never change any column of the workbook except `ลิงก์รูป` (N). Load it with openpyxl without `data_only`, so the formulas survive the save. Make a backup `docs/party-cards.backup.xlsx` before the first write.

## Folder layout (create if missing)

```
assets/party-cards/
  raw/<รหัสเกม>/            <- I drop generated images here, any of .png .jpg .jpeg .webp
  cutout/<รหัสเกม>/<id>.png <- background removed, transparent PNG
  print/<รหัสเกม>/<id>.png  <- full card, 825x1125 px (2.75x3.75 in at 300 dpi, poker size + 1/8 in bleed)
  report.md                <- status per id
taikeng-web/public/party/cards/<รหัสเกม lowercase>/<id>.webp  <- for the app, 600 px wide, quality 82
docs/party-cards-prompts/
  all.csv                  <- id, game, card name, prompt (UTF-8 with BOM so Excel and Google Sheets read Thai)
  <รหัสเกม>.txt            <- one prompt per line, prefixed with the id
docs/party-cards-figma.csv <- data for Figma sync (see below)
```

Add `assets/party-cards/raw/` and `assets/party-cards/cutout/` to `.gitignore`.

## Scripts (one CLI, subcommands)

`python tools/party_cards/cards.py <command>`

1. `prompts`: write `docs/party-cards-prompts/all.csv` and one `.txt` per game from the workbook.
2. `ingest`: scan `assets/party-cards/raw/**`. Match each file to an id. The id can appear anywhere in the filename, case-insensitive, and `ON_02`, `on-2` and `ON-02` all mean `ON-02`. If several files match one id, keep the newest and list the others in the report. Files that match no id go into the report as "unmatched". Do not delete raw files.
3. `cutout`: remove the background of each matched raw image with `rembg` running locally (model `isnet-general-use`). Save it to `cutout/`. Skip a file whose cutout is newer than the raw. Do not upload images to any online service.
4. `print`: from the raw image (not the cutout), center-crop to a 2.75:3.75 ratio and resize to 825x1125 with Lanczos. Save it to `print/`.
5. `web`: from `print/`, write the `.webp` files into `taikeng-web/public/party/cards/<code>/`.
6. `link`: write the relative path of the print image (e.g. `assets/party-cards/print/ON/ON-02.png`) into column N for each id that has one. Leave the other rows untouched.
7. `figma`: write `docs/party-cards-figma.csv` (UTF-8 with BOM) with columns `id, game, type, name, side, border_hex, skill, count, image` where `image` is the absolute path of the print PNG. Rows without an image keep `image` empty.
8. `report`: write `assets/party-cards/report.md` with a table per game: id, card name, raw found, cutout, print, web, and lists of missing ids, duplicates and unmatched files. Print a short summary to the console.
9. `all`: run prompts, ingest, cutout, print, web, link, figma and report in that order.

## Requirements

- Dependencies: `openpyxl`, `Pillow`, `rembg[cpu]`. Put them in `tools/party_cards/requirements.txt` and tell me the install command. Don't install anything globally without telling me.
- All file reading and writing is UTF-8. Thai text must round-trip correctly.
- Re-running any command must be safe: skip up-to-date outputs, never delete raw images.
- Add `tools/party_cards/README.md` in Thai that explains the folders and each command, in a few lines each.
- Test with dummy images: create three solid-color PNGs named `ON-02.png`, `on_3 final.jpg` and `unknown.png` in a temp folder (not in `raw/`). Point the scripts at that folder with an optional `--raw` flag, and show me the report. Then delete the temp folder.
- When done, list the files you created or changed. Stop and wait for me. Do not commit.
