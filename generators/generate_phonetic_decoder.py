#!/usr/bin/env python3
"""
Generate Phonetic Decoder 600++ Master Dataset
Lead Data Engineer & Computational Linguist
Coverage: 52 Countries, 624 Words/Phrases (12 items per country: min 10, max 15)
"""

import os
import json
import re
import urllib.parse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from phonetic_data.asia_east_se import ASIA_EAST_SE
from phonetic_data.south_asia_mideast import SOUTH_ASIA_MIDEAST
from phonetic_data.europe_west_north import EUROPE_WEST_NORTH
from phonetic_data.europe_east_south import EUROPE_EAST_SOUTH
from phonetic_data.americas_africa_oceania import AMERICAS_AFRICA_OCEANIA

def make_hangman_pattern(romanized: str) -> str:
    words = romanized.strip().split()
    word_patterns = []
    for word in words:
        pattern = " ".join(["_" for _ in word])
        word_patterns.append(pattern)
    return "   ".join(word_patterns)

def validate_romanized(text: str) -> bool:
    return bool(re.match(r"^[a-z]+( [a-z]+)*$", text))

def build_audio_url(original_text: str, lang_code: str) -> str:
    encoded_text = urllib.parse.quote(original_text.strip())
    return f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded_text}&tl={lang_code}&client=tw-ob"

def main():
    print("=== Generating Phonetic Decoder 600++ Master Dataset ===")

    modules = [
        ("Asia East & Southeast", ASIA_EAST_SE),
        ("South Asia & Middle East", SOUTH_ASIA_MIDEAST),
        ("Europe West & North", EUROPE_WEST_NORTH),
        ("Europe East & South", EUROPE_EAST_SOUTH),
        ("Americas, Africa & Oceania", AMERICAS_AFRICA_OCEANIA),
    ]

    master_list = []
    global_idx = 1

    for region_name, items in modules:
        for item in items:
            rom = item["romanized_answer"].strip().lower()
            assert validate_romanized(rom), f"Regex validation failed: '{rom}' for country '{item['country']}'"

            words = rom.split()
            word_count = len(words)
            letter_count = sum(len(w) for w in words)
            pattern = make_hangman_pattern(rom)
            audio_url = build_audio_url(item["original_text"], item["lang_code"])

            rec = {
                "id": f"PHON_{global_idx:04d}",
                "region": region_name,
                "country": item["country"],
                "language": item["language"],
                "lang_code": item["lang_code"],
                "script": item["script"],
                "category": item["category"],
                "original_text": item["original_text"],
                "romanized_answer": rom,
                "letter_count": letter_count,
                "word_count": word_count,
                "hangman_pattern": pattern,
                "meaning_th": item["meaning_th"],
                "pronunciation_guide_th": item["pronunciation_guide_th"],
                "fun_fact_context": item["fun_fact_context"],
                "audio_url": audio_url
            }
            master_list.append(rec)
            global_idx += 1

    total_count = len(master_list)
    print(f"Total vocabulary items generated: {total_count}")
    assert total_count >= 600, f"Total items {total_count} is less than 600!"

    # Country distribution verification
    countries = {}
    for item in master_list:
        c = item["country"]
        countries[c] = countries.get(c, 0) + 1

    print(f"Distinct countries: {len(countries)}")
    for c, cnt in countries.items():
        assert 10 <= cnt <= 15, f"Country {c} has {cnt} items (must be 10..15)"

    # Save to JSON in data directory
    output_dir = "data" if os.path.exists("data") else os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(output_dir, exist_ok=True)

    json_path = os.path.join(output_dir, "Phonetic_Decoder_MasterData.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(master_list, f, ensure_ascii=False, indent=2)
    print(f"Saved: {json_path}")

    # Create Excel Workbook
    wb = Workbook()
    
    # Styles
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=10, bold=True)
    font_regular = Font(name="Calibri", size=10)
    font_code = Font(name="Consolas", size=10, color="0B5394")
    font_pattern = Font(name="Consolas", size=10, bold=True, color="1E4620")
    
    fill_header_navy = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    fill_header_teal = PatternFill(start_color="0E6251", end_color="0E6251", fill_type="solid")
    fill_alt = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_wrap = Alignment(horizontal="left", vertical="center", wrap_text=True)
    
    thin_border = Border(
        left=Side(style="thin", color="E0E0E0"),
        right=Side(style="thin", color="E0E0E0"),
        top=Side(style="thin", color="E0E0E0"),
        bottom=Side(style="thin", color="E0E0E0")
    )

    columns_def = [
        ("ID", "id", 12, align_center, font_bold),
        ("Region", "region", 22, align_left, font_regular),
        ("Country", "country", 18, align_left, font_bold),
        ("Language", "language", 22, align_left, font_regular),
        ("Code", "lang_code", 8, align_center, font_code),
        ("Script", "script", 18, align_left, font_regular),
        ("Category", "category", 22, align_left, font_code),
        ("Original Text", "original_text", 24, align_left, font_bold),
        ("Romanized Answer", "romanized_answer", 24, align_left, font_code),
        ("Letters", "letter_count", 8, align_center, font_regular),
        ("Words", "word_count", 8, align_center, font_regular),
        ("Hangman Pattern", "hangman_pattern", 32, align_left, font_pattern),
        ("Meaning (Thai)", "meaning_th", 40, align_wrap, font_regular),
        ("Pronunciation Guide (TH)", "pronunciation_guide_th", 26, align_left, font_regular),
        ("Cultural Context / Fun Fact", "fun_fact_context", 48, align_wrap, font_regular),
        ("Google TTS Audio URL", "audio_url", 55, align_left, font_regular),
    ]

    # Sheet 1: All_624_Vocabulary
    ws_all = wb.active
    ws_all.title = "All_624_Vocabulary"
    ws_all.views.sheetView[0].showGridLines = True

    # Headers
    for c_idx, col in enumerate(columns_def, 1):
        cell = ws_all.cell(row=1, column=c_idx, value=col[0])
        cell.font = font_header
        cell.fill = fill_header_navy
        cell.alignment = align_center
        ws_all.column_dimensions[get_column_letter(c_idx)].width = col[2]

    ws_all.row_dimensions[1].height = 28

    # Rows
    for r_idx, item in enumerate(master_list, 2):
        ws_all.row_dimensions[r_idx].height = 24
        is_alt = (r_idx % 2 == 1)
        for c_idx, col in enumerate(columns_def, 1):
            val = item.get(col[1])
            cell = ws_all.cell(row=r_idx, column=c_idx, value=val)
            cell.font = col[4]
            cell.alignment = col[3]
            cell.border = thin_border
            if is_alt:
                cell.fill = fill_alt

    # Sheet 2: Country_Summary
    ws_country = wb.create_sheet(title="Country_Summary")
    ws_country.views.sheetView[0].showGridLines = True
    c_headers = ["Country", "Region", "Language", "Lang Code", "Script Type", "Vocabulary Count", "Status"]
    c_widths = [20, 26, 24, 12, 22, 18, 12]
    
    for c_idx, h in enumerate(c_headers, 1):
        cell = ws_country.cell(row=1, column=c_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header_teal
        cell.alignment = align_center
        ws_country.column_dimensions[get_column_letter(c_idx)].width = c_widths[c_idx - 1]

    # Populate Country Summary
    country_rows = []
    seen = set()
    for item in master_list:
        c = item["country"]
        if c not in seen:
            seen.add(c)
            country_rows.append({
                "country": c,
                "region": item["region"],
                "language": item["language"],
                "lang_code": item["lang_code"],
                "script": item["script"],
                "count": countries[c],
                "status": "Ready"
            })

    for r_idx, crow in enumerate(country_rows, 2):
        ws_country.row_dimensions[r_idx].height = 20
        ws_country.cell(row=r_idx, column=1, value=crow["country"]).font = font_bold
        ws_country.cell(row=r_idx, column=2, value=crow["region"]).font = font_regular
        ws_country.cell(row=r_idx, column=3, value=crow["language"]).font = font_regular
        ws_country.cell(row=r_idx, column=4, value=crow["lang_code"]).alignment = align_center
        ws_country.cell(row=r_idx, column=5, value=crow["script"]).font = font_regular
        c_cell = ws_country.cell(row=r_idx, column=6, value=crow["count"])
        c_cell.font = font_bold
        c_cell.alignment = align_center
        s_cell = ws_country.cell(row=r_idx, column=7, value=crow["status"])
        s_cell.font = font_bold
        s_cell.alignment = align_center
        for c_idx in range(1, 8):
            ws_country.cell(row=r_idx, column=c_idx).border = thin_border

    # Sheet 3: Category_Summary
    ws_cat = wb.create_sheet(title="Category_Summary")
    ws_cat.views.sheetView[0].showGridLines = True
    cat_headers = ["Category Name", "Item Count", "Sample Country"]
    cat_widths = [30, 16, 25]
    for c_idx, h in enumerate(cat_headers, 1):
        cell = ws_cat.cell(row=1, column=c_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header_teal
        cell.alignment = align_center
        ws_cat.column_dimensions[get_column_letter(c_idx)].width = cat_widths[c_idx - 1]

    cats = {}
    for item in master_list:
        cat = item["category"]
        if cat not in cats:
            cats[cat] = {"count": 0, "country": item["country"]}
        cats[cat]["count"] += 1

    for r_idx, (cat_name, info) in enumerate(sorted(cats.items()), 2):
        ws_cat.row_dimensions[r_idx].height = 20
        ws_cat.cell(row=r_idx, column=1, value=cat_name).font = font_code
        c_cell = ws_cat.cell(row=r_idx, column=2, value=info["count"])
        c_cell.font = font_bold
        c_cell.alignment = align_center
        ws_cat.cell(row=r_idx, column=3, value=info["country"]).font = font_regular
        for c_idx in range(1, 4):
            ws_cat.cell(row=r_idx, column=c_idx).border = thin_border

    # Regional Sheets (5 sheets)
    regional_groups = [
        ("Asia_East_SE", "Asia East & Southeast"),
        ("South_Asia_MidEast", "South Asia & Middle East"),
        ("Europe_West_North", "Europe West & North"),
        ("Europe_East_South", "Europe East & South"),
        ("Americas_Africa_Oceania", "Americas, Africa & Oceania"),
    ]

    for sheet_title, reg_name in regional_groups:
        ws_reg = wb.create_sheet(title=sheet_title)
        ws_reg.views.sheetView[0].showGridLines = True
        
        # Headers
        for c_idx, col in enumerate(columns_def, 1):
            cell = ws_reg.cell(row=1, column=c_idx, value=col[0])
            cell.font = font_header
            cell.fill = fill_header_navy
            cell.alignment = align_center
            ws_reg.column_dimensions[get_column_letter(c_idx)].width = col[2]

        reg_items = [it for it in master_list if it["region"] == reg_name]
        for r_idx, item in enumerate(reg_items, 2):
            ws_reg.row_dimensions[r_idx].height = 24
            is_alt = (r_idx % 2 == 1)
            for c_idx, col in enumerate(columns_def, 1):
                val = item.get(col[1])
                cell = ws_reg.cell(row=r_idx, column=c_idx, value=val)
                cell.font = col[4]
                cell.alignment = col[3]
                cell.border = thin_border
                if is_alt:
                    cell.fill = fill_alt

    # Save Excel
    excel_path = os.path.join(output_dir, "Phonetic_Decoder_MasterData.xlsx")
    wb.save(excel_path)
    print(f"Saved: {excel_path} ({len(wb.sheetnames)} sheets)")

    print("\n" + "=" * 50)
    print("PHONETIC DECODER 600++ MASTER DATA GENERATION COMPLETE:")
    print(f" - Total Vocabulary Items: {total_count}")
    print(f" - Total Countries: {len(countries)}")
    print(f" - Min items per country: {min(countries.values())}")
    print(f" - Max items per country: {max(countries.values())}")
    print(f" - Hangman Regex: 100% VALIDATED (^[a-z]+( [a-z]+)*$)")
    print(f" - Google Translate TTS URLs: 100% GENERATED (client=tw-ob)")
    print("=" * 50)

if __name__ == "__main__":
    main()

