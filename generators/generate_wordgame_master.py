#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WordGame Master Data Generator (Hangman, Spelling Bee, Anagram)
Author: Lead Data Engineer & English Exam Specialist
Produces 500++ high-quality English vocabulary words across 14 diverse categories.
"""

import os
import sys
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Ensure local import path
sys.path.insert(0, os.path.dirname(__file__))

from wordgame_data.animals_food import ANIMALS_FOOD_DATA
from wordgame_data.occupations_items import OCCUPATIONS_ITEMS_DATA
from wordgame_data.actions_emotions import ACTIONS_EMOTIONS_DATA
from wordgame_data.places_nature import PLACES_NATURE_DATA
from wordgame_data.body_clothing_sports import BODY_CLOTHING_SPORTS_DATA
from wordgame_data.tech_travel_office import TECH_TRAVEL_OFFICE_DATA

MASTER_DATA = (
    ANIMALS_FOOD_DATA
    + OCCUPATIONS_ITEMS_DATA
    + ACTIONS_EMOTIONS_DATA
    + PLACES_NATURE_DATA
    + BODY_CLOTHING_SPORTS_DATA
    + TECH_TRAVEL_OFFICE_DATA
)

def validate_dataset(data):
    print(f"=== Validating {len(data)} Vocabulary Words ===")
    seen_words = set()
    errors = []

    for idx, item in enumerate(data, 1):
        w = item.get("word", "").strip()
        cat = item.get("category", "").strip()
        diff = item.get("difficulty", "").strip()
        trans = item.get("translation_th", "").strip()
        hint_en = item.get("hint_en", "").strip()
        hint_th = item.get("hint_th", "").strip()
        length = item.get("length", 0)

        # 1. Check uppercase and alpha
        if not w.isupper() or not w.isalpha():
            errors.append(f"Row {idx}: Word '{w}' must be uppercase letters only.")

        # 2. Check length constraints (4 to 10)
        if not (4 <= len(w) <= 10):
            errors.append(f"Row {idx}: Word '{w}' length {len(w)} not in range [4, 10].")

        if len(w) != length:
            errors.append(f"Row {idx}: Word '{w}' length mismatch: len is {len(w)} but length field is {length}.")

        # 3. Check uniqueness
        if w in seen_words:
            errors.append(f"Row {idx}: Duplicate word '{w}' found!")
        seen_words.add(w)

        # 4. Check difficulty
        if diff not in ("Basic", "Intermediate"):
            errors.append(f"Row {idx}: Difficulty '{diff}' must be 'Basic' or 'Intermediate'.")

        # 5. Check hints and translations
        if not trans:
            errors.append(f"Row {idx}: Empty translation_th for '{w}'.")
        if not hint_en:
            errors.append(f"Row {idx}: Empty hint_en for '{w}'.")
        if not hint_th:
            errors.append(f"Row {idx}: Empty hint_th for '{w}'.")

        # 6. Check that translation_th does NOT appear in hint_th
        # Ignore trivial single character particles if any, but trans should not be in hint_th
        if trans in hint_th:
            errors.append(f"Row {idx}: Word '{w}' - translation_th '{trans}' is found inside hint_th: '{hint_th}'")

    if errors:
        print(f"FAILED with {len(errors)} validation errors:")
        for e in errors[:20]:
            print("  -", e)
        if len(errors) > 20:
            print(f"  ... and {len(errors) - 20} more errors.")
        sys.exit(1)

    print(f"PASS: All {len(data)} items passed all validation rules perfectly!")
    assert len(data) >= 500, f"Expected 500++ words, got {len(data)}"


def compute_difficulty_tier(item):
    diff = item.get("difficulty", "Basic")
    length = item.get("length", len(item["word"]))
    if diff == "Basic" and length <= 6:
        return "Easy"
    elif (diff == "Basic" and length >= 7) or (diff == "Intermediate" and length <= 6):
        return "Medium"
    else:
        return "Hard"


def export_tsv(data, filepath):
    headers = ["word", "length", "category", "difficulty", "difficulty_tier", "translation_th", "hint_en", "hint_th"]
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\t".join(headers) + "\n")
        for item in data:
            row = [
                item["word"],
                str(item["length"]),
                item["category"],
                item["difficulty"],
                compute_difficulty_tier(item),
                item["translation_th"],
                item["hint_en"],
                item["hint_th"]
            ]
            f.write("\t".join(row) + "\n")
    print(f"SUCCESS Saved TSV: {filepath} ({len(data)} rows)")


def export_json(data, filepath):
    processed = []
    for item in data:
        it = dict(item)
        it['difficulty_tier'] = compute_difficulty_tier(it)
        processed.append(it)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(processed, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS Saved JSON: {filepath} ({len(processed)} items)")


def export_excel(data, filepath):
    wb = openpyxl.Workbook()

    # 1. Main Sheet
    ws = wb.active
    ws.title = "WordGame_MasterData"
    ws.views.sheetView[0].showGridLines = True

    # Styling constants
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    fill_header = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    font_data = Font(name="Segoe UI", size=10)
    font_bold = Font(name="Segoe UI", size=10, bold=True)
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)

    fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    fill_basic = PatternFill(start_color="E2F0D9", end_color="E2F0D9", fill_type="solid")
    fill_intermediate = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")

    thin_border = Border(
        left=Side(style="thin", color="E0E0E0"),
        right=Side(style="thin", color="E0E0E0"),
        top=Side(style="thin", color="E0E0E0"),
        bottom=Side(style="thin", color="E0E0E0")
    )

    headers = [
        ("word", "Word (คำศัพท์)"),
        ("length", "Length (ความยาว)"),
        ("category", "Category (หมวดหมู่)"),
        ("difficulty", "Difficulty (ระดับความยาก)"),
        ("difficulty_tier", "Difficulty Tier (Easy/Med/Hard)"),
        ("translation_th", "Translation TH (คำแปลภาษาไทย)"),
        ("hint_en", "Hint EN (คำใบ้ภาษาอังกฤษ)"),
        ("hint_th", "Hint TH (คำใบ้ภาษาไทย)"),
    ]

    # Write Headers
    for col_idx, (col_id, col_label) in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_id)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
    ws.row_dimensions[1].height = 28

    # Write Data
    for r_idx, item in enumerate(data, 2):
        ws.row_dimensions[r_idx].height = 22
        is_even = (r_idx % 2 == 0)

        tier = compute_difficulty_tier(item)

        # Word
        c1 = ws.cell(row=r_idx, column=1, value=item["word"])
        c1.font = font_bold
        c1.alignment = align_center

        # Length
        c2 = ws.cell(row=r_idx, column=2, value=item["length"])
        c2.font = font_data
        c2.alignment = align_center

        # Category
        c3 = ws.cell(row=r_idx, column=3, value=item["category"])
        c3.font = font_data
        c3.alignment = align_center

        # Difficulty
        c4 = ws.cell(row=r_idx, column=4, value=item["difficulty"])
        c4.font = font_bold
        c4.alignment = align_center
        c4.fill = fill_basic if item["difficulty"] == "Basic" else fill_intermediate

        # Difficulty Tier
        c5 = ws.cell(row=r_idx, column=5, value=tier)
        c5.font = font_bold
        c5.alignment = align_center

        # Translation TH
        c6 = ws.cell(row=r_idx, column=6, value=item["translation_th"])
        c6.font = font_data
        c6.alignment = align_left

        # Hint EN
        c7 = ws.cell(row=r_idx, column=7, value=item["hint_en"])
        c7.font = font_data
        c7.alignment = align_left

        # Hint TH
        c8 = ws.cell(row=r_idx, column=8, value=item["hint_th"])
        c8.font = font_data
        c8.alignment = align_left

        for col_idx in [1, 2, 3, 5, 6, 7, 8]:
            cell = ws.cell(row=r_idx, column=col_idx)
            cell.border = thin_border
            if is_even and col_idx != 4:
                cell.fill = fill_zebra
        c4.border = thin_border

    # Adjust Column Widths
    col_widths = {
        1: 16, # word
        2: 10, # length
        3: 22, # category
        4: 16, # difficulty
        5: 18, # difficulty_tier
        6: 28, # translation_th
        7: 55, # hint_en
        8: 65, # hint_th
    }
    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # Enable AutoFilter
    ws.auto_filter.ref = f"A1:H{len(data)+1}"

    # 2. Category Summary Sheet
    ws_cat = wb.create_sheet(title="Category_Summary")
    ws_cat.views.sheetView[0].showGridLines = True
    cat_headers = ["Category", "Total Words", "Basic", "Intermediate", "Avg Length"]
    for col_idx, h in enumerate(cat_headers, 1):
        cell = ws_cat.cell(row=1, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
    ws_cat.row_dimensions[1].height = 26

    # Aggregate categories
    cat_stats = {}
    for item in data:
        c = item["category"]
        if c not in cat_stats:
            cat_stats[c] = {"total": 0, "Basic": 0, "Intermediate": 0, "lengths": []}
        cat_stats[c]["total"] += 1
        cat_stats[c][item["difficulty"]] += 1
        cat_stats[c]["lengths"].append(item["length"])

    for r_idx, (cat_name, stats) in enumerate(sorted(cat_stats.items()), 2):
        ws_cat.row_dimensions[r_idx].height = 20
        c1 = ws_cat.cell(row=r_idx, column=1, value=cat_name)
        c2 = ws_cat.cell(row=r_idx, column=2, value=stats["total"])
        c3 = ws_cat.cell(row=r_idx, column=3, value=stats["Basic"])
        c4 = ws_cat.cell(row=r_idx, column=4, value=stats["Intermediate"])
        avg_len = round(sum(stats["lengths"]) / len(stats["lengths"]), 1)
        c5 = ws_cat.cell(row=r_idx, column=5, value=avg_len)

        c1.font = font_bold
        c1.alignment = align_left
        for col_idx, cell in enumerate([c2, c3, c4, c5], 2):
            cell.font = font_data
            cell.alignment = align_center
        for col_idx in range(1, 6):
            ws_cat.cell(row=r_idx, column=col_idx).border = thin_border

    cat_widths = {1: 25, 2: 15, 3: 12, 4: 15, 5: 14}
    for col_idx, w in cat_widths.items():
        ws_cat.column_dimensions[get_column_letter(col_idx)].width = w

    # 3. Length Distribution Sheet
    ws_len = wb.create_sheet(title="Length_Distribution")
    ws_len.views.sheetView[0].showGridLines = True
    len_headers = ["Word Length (Characters)", "Word Count", "Percentage"]
    for col_idx, h in enumerate(len_headers, 1):
        cell = ws_len.cell(row=1, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
    ws_len.row_dimensions[1].height = 26

    len_counts = {}
    for item in data:
        l = item["length"]
        len_counts[l] = len_counts.get(l, 0) + 1

    for r_idx, l in enumerate(range(4, 11), 2):
        ws_len.row_dimensions[r_idx].height = 20
        cnt = len_counts.get(l, 0)
        pct = f"{(cnt / len(data)) * 100:.1f}%"
        c1 = ws_len.cell(row=r_idx, column=1, value=f"{l} Letters")
        c2 = ws_len.cell(row=r_idx, column=2, value=cnt)
        c3 = ws_len.cell(row=r_idx, column=3, value=pct)

        c1.font = font_bold
        c1.alignment = align_center
        c2.font = font_data
        c2.alignment = align_center
        c3.font = font_data
        c3.alignment = align_center
        for col_idx in range(1, 4):
            ws_len.cell(row=r_idx, column=col_idx).border = thin_border

    len_widths = {1: 28, 2: 16, 3: 16}
    for col_idx, w in len_widths.items():
        ws_len.column_dimensions[get_column_letter(col_idx)].width = w

    wb.save(filepath)
    print(f"SUCCESS Saved Excel: {filepath}")


def main():
    validate_dataset(MASTER_DATA)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    tsv_path = os.path.join(data_dir, "WordGame_MasterData.tsv")
    xlsx_path = os.path.join(data_dir, "WordGame_MasterData.xlsx")
    json_path = os.path.join(data_dir, "WordGame_MasterData.json")

    export_tsv(MASTER_DATA, tsv_path)
    export_excel(MASTER_DATA, xlsx_path)
    export_json(MASTER_DATA, json_path)

    # Print summary statistics
    print("\n" + "=" * 50)
    print(f"TOTAL WORDS GENERATED: {len(MASTER_DATA)}")
    print("=" * 50)

    cats = {}
    diffs = {"Basic": 0, "Intermediate": 0}
    lens = {}
    for item in MASTER_DATA:
        cats[item["category"]] = cats.get(item["category"], 0) + 1
        diffs[item["difficulty"]] += 1
        lens[item["length"]] = lens.get(item["length"], 0) + 1

    print("\nCategories Distribution (14 Categories):")
    for c, cnt in sorted(cats.items(), key=lambda x: -x[1]):
        print(f"  - {c:25s}: {cnt:3d} words")

    print("\nDifficulty Distribution:")
    for d, cnt in diffs.items():
        print(f"  - {d:15s}: {cnt:3d} words ({(cnt/len(MASTER_DATA))*100:.1f}%)")

    print("\nWord Length Distribution (4 to 10 letters):")
    for l in sorted(lens.keys()):
        print(f"  - {l:2d} letters: {lens[l]:3d} words ({(lens[l]/len(MASTER_DATA))*100:.1f}%)")

    print("\nSUCCESS: All files generated and verified perfectly!")

if __name__ == "__main__":
    main()
