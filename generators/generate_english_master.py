#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
English Proficiency Master Data Builder (400 Items Expanded Edition)
Lead English Teacher & Exam Developer (TOEIC, IELTS, CEFR Expert)
8 Game Modes x 50 High-Yield Questions = 400 Production-Grade Master Questions
Evenly distributed across Basic (A1-A2), Intermediate (B1-B2), and Advanced (C1-C2).
"""

import os
import sys
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from generators.english_data.part1_visual_translate import PART1_QUESTIONS
from generators.english_data.part2_synonym_grammar import PART2_QUESTIONS
from generators.english_data.part3_error_echo import PART3_QUESTIONS
from generators.english_data.part4_scramble_sound import PART4_QUESTIONS

MASTER_ENGLISH_DATA = PART1_QUESTIONS + PART2_QUESTIONS + PART3_QUESTIONS + PART4_QUESTIONS
for item in MASTER_ENGLISH_DATA:
    if "image_url" not in item:
        item["image_url"] = None

MODE_METADATA = [
    {
        "game_mode": "visual_vocab",
        "mode_name_th": "ทายคำศัพท์จากรูปภาพ",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Visual Cognition, High-Frequency Lexical Retrieval (TOEIC Part 1)",
        "sample_item": "Receipt, Scaffolding, Itinerary, Archipelago, Observatory, Blueprint"
    },
    {
        "game_mode": "translate_rush",
        "mode_name_th": "แปลประโยค/คำศัพท์ (สลับ TH-EN / EN-TH)",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Bidirectional Translation, Collocations, Syntax Transfer",
        "sample_item": "Please submit your application..., Notwithstanding severe economic volatility..."
    },
    {
        "game_mode": "synonym_strike",
        "mode_name_th": "คำศัพท์ความหมายเหมือน/ตรงข้าม",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Synonyms & Antonyms, Paraphrasing Skills (IELTS Reading)",
        "sample_item": "postpone -> delay, mandatory <-> optional, ubiquitous -> omnipresent"
    },
    {
        "game_mode": "grammar_fill",
        "mode_name_th": "เติมคำในช่องว่างให้ถูกหลักแกรมม่า",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Tenses, Subjunctive Mood, Causative Verbs, Inversion, Conditionals",
        "sample_item": "Seldom have we witnessed..., Despite the torrential rain..."
    },
    {
        "game_mode": "error_hunter",
        "mode_name_th": "หาจุดผิดไวยากรณ์ในประโยค",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Error Identification, Parallel Structure, Proximity Rule, Uncountable Nouns",
        "sample_item": "Despite of -> Despite, The information were -> was, Neither... nor..."
    },
    {
        "game_mode": "echo_dictation",
        "mode_name_th": "ฟังเสียงและสะกดคำ (Typing Mode)",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Phonemic Awareness, Orthographic Accuracy, Tricky Spelling Rules",
        "sample_item": "schedule, accommodation, maintenance, bureaucracy, idiosyncrasy"
    },
    {
        "game_mode": "audio_scramble",
        "mode_name_th": "เรียงประโยคจากเสียงที่ได้ยิน",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Auditory Memory, Syntactic Sequencing, Complex Clauses",
        "sample_item": "Under no circumstances should..., Had the management foreseen..."
    },
    {
        "game_mode": "fill_in_the_sound",
        "mode_name_th": "ฟังบทสนทนาและเติมคำในช่องว่าง",
        "count": 50,
        "cefr_range": "A1 - C2",
        "skills_tested": "Acoustic Discrimination, Contextual Deduction, Idiomatic Collocations",
        "sample_item": "convenience store, side effects, under pressure, supply chain disruptions"
    }
]

CEFR_METADATA = [
    {
        "difficulty_level": "Basic",
        "cefr_equivalent": "A1 - A2 (Elementary / Pre-Intermediate)",
        "toeic_equivalent": "100 - 450",
        "ielts_equivalent": "3.0 - 4.5",
        "count": 118,
        "percentage": "29.5%",
        "description": "คำศัพท์พื้นฐานในชีวิตประจำวัน แกรมม่าพื้นฐาน (Present Simple, Preposition, S-V Agreement)"
    },
    {
        "difficulty_level": "Intermediate",
        "cefr_equivalent": "B1 - B2 (Independent User / Business English)",
        "toeic_equivalent": "500 - 780",
        "ielts_equivalent": "5.0 - 6.5",
        "count": 172,
        "percentage": "43.0%",
        "description": "ภาษาอังกฤษธุรกิจ การประชุม การเดินทาง ข่าวสาร ไวยากรณ์ขั้นกลาง (Conditionals, Participles, Causatives)"
    },
    {
        "difficulty_level": "Advanced",
        "cefr_equivalent": "C1 - C2 (Proficient User / Academic & Executive)",
        "toeic_equivalent": "800 - 990",
        "ielts_equivalent": "7.0 - 9.0",
        "count": 110,
        "percentage": "27.5%",
        "description": "ศัพท์วิชาการขั้นสูง ไวยากรณ์ชั้นสูง (Negative Inversion, Subjunctive Mood, Parallelism, Nuanced Lexicon)"
    }
]

def main():
    print(f"=== Validating {len(MASTER_ENGLISH_DATA)} English Proficiency Master Questions ===")

    # 1. Validation Assertions
    assert len(MASTER_ENGLISH_DATA) == 400, f"Expected 400 items, got {len(MASTER_ENGLISH_DATA)}"

    seen_ids = set()
    mode_counts = {}
    diff_counts = {}

    for item in MASTER_ENGLISH_DATA:
        qid = item["question_id"]
        mode = item["game_mode"]
        diff = item["difficulty_level"]

        assert qid not in seen_ids, f"Duplicate question_id: {qid}"
        seen_ids.add(qid)

        mode_counts[mode] = mode_counts.get(mode, 0) + 1
        diff_counts[diff] = diff_counts.get(diff, 0) + 1

        assert len(item["question_text"]) > 0, f"Empty question_text in {qid}"
        assert len(item["media_hint"]) > 0, f"Empty media_hint in {qid}"
        assert len(item["correct_answer"]) > 0, f"Empty correct_answer in {qid}"
        assert len(item["choices"]) > 0, f"Empty choices in {qid}"
        assert len(item["explanation_th"]) > 0, f"Empty explanation_th in {qid}"

        # If not echo_dictation, choices must contain 4 options separated by |
        if mode != "echo_dictation":
            options = [c.strip() for c in item["choices"].split("|")]
            assert len(options) == 4, f"Question {qid} in mode {mode} must have 4 choices, got {len(options)}"
            assert item["correct_answer"] in options, f"Question {qid} correct_answer '{item['correct_answer']}' not in choices: {options}"
        else:
            assert item["choices"] == "NULL", f"echo_dictation {qid} choices must be NULL"

    print(f"Game Modes Breakdown (Total {len(mode_counts)} modes):")
    for m, c in mode_counts.items():
        print(f"  - {m}: {c} questions")
        assert c == 50, f"Mode '{m}' does not have exactly 50 questions"

    print(f"Difficulty Breakdown (Total {len(diff_counts)} levels):")
    for d, c in diff_counts.items():
        print(f"  - {d}: {c} questions")
    assert diff_counts["Basic"] == 118
    assert diff_counts["Intermediate"] == 172
    assert diff_counts["Advanced"] == 110

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # 2. Export JSON
    json_path = os.path.join(data_dir, "English_MasterData.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(MASTER_ENGLISH_DATA, f, ensure_ascii=False, indent=2)
    print(f"SUCCESS Saved JSON: {json_path} ({len(MASTER_ENGLISH_DATA)} items)")

    # 3. Export Excel (English_MasterData.xlsx)
    wb = Workbook()

    # --- Sheet 1: English_MasterData (Main Table) ---
    ws_main = wb.active
    ws_main.title = "English_MasterData"
    ws_main.views.sheetView[0].showGridLines = True

    headers = [
        "question_id",
        "game_mode",
        "difficulty_level",
        "question_text",
        "image_url",
        "media_hint",
        "correct_answer",
        "choices",
        "explanation_th"
    ]

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    top_left_align = Alignment(horizontal="left", vertical="top", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    ws_main.append(headers)
    ws_main.row_dimensions[1].height = 28

    for col_idx in range(1, len(headers) + 1):
        cell = ws_main.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = thin_border

    zebra_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    regular_font = Font(name="Segoe UI", size=10, color="1F2937")
    id_font = Font(name="Segoe UI", size=10, bold=True, color="1F4E79")
    ans_font = Font(name="Segoe UI", size=10, bold=True, color="047857")

    # Difficulty badges
    diff_fills = {
        "Basic": PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid"),
        "Intermediate": PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid"),
        "Advanced": PatternFill(start_color="F5F3FF", end_color="F5F3FF", fill_type="solid")
    }
    diff_fonts = {
        "Basic": Font(name="Segoe UI", size=10, bold=True, color="065F46"),
        "Intermediate": Font(name="Segoe UI", size=10, bold=True, color="1E40AF"),
        "Advanced": Font(name="Segoe UI", size=10, bold=True, color="5B21B6")
    }

    for row_idx, item in enumerate(MASTER_ENGLISH_DATA, 2):
        row_data = [
            item["question_id"],
            item["game_mode"],
            item["difficulty_level"],
            item["question_text"],
            item.get("image_url") or "",
            item.get("media_hint") or "",
            item["correct_answer"],
            item["choices"],
            item["explanation_th"]
        ]
        ws_main.append(row_data)
        ws_main.row_dimensions[row_idx].height = 42
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(headers) + 1):
            cell = ws_main.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border

            if col_idx == 1:
                cell.font = id_font
                cell.alignment = center_align
            elif col_idx == 2:
                cell.font = regular_font
                cell.alignment = center_align
            elif col_idx == 3:
                d_level = item["difficulty_level"]
                cell.fill = diff_fills.get(d_level, fill)
                cell.font = diff_fonts.get(d_level, regular_font)
                cell.alignment = center_align
            elif col_idx == 7:
                cell.font = ans_font
                cell.alignment = center_align
            elif col_idx in [4, 5, 6, 8]:
                cell.font = regular_font
                cell.alignment = left_align
            elif col_idx == 9:
                cell.font = regular_font
                cell.alignment = top_left_align

    ws_main.column_dimensions["A"].width = 16
    ws_main.column_dimensions["B"].width = 20
    ws_main.column_dimensions["C"].width = 18
    ws_main.column_dimensions["D"].width = 46
    ws_main.column_dimensions["E"].width = 50
    ws_main.column_dimensions["F"].width = 38
    ws_main.column_dimensions["G"].width = 24
    ws_main.column_dimensions["H"].width = 40
    ws_main.column_dimensions["I"].width = 65
    ws_main.column_dimensions["F"].width = 24
    ws_main.column_dimensions["G"].width = 40
    ws_main.column_dimensions["H"].width = 65

    # --- Sheet 2: Mode_Summary ---
    ws_mode = wb.create_sheet(title="Mode_Summary")
    ws_mode.views.sheetView[0].showGridLines = True

    mode_headers = ["game_mode", "mode_name_th", "count", "cefr_range", "skills_tested", "sample_item"]
    ws_mode.append(mode_headers)
    ws_mode.row_dimensions[1].height = 28

    sum_header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    for col_idx in range(1, len(mode_headers) + 1):
        c = ws_mode.cell(row=1, column=col_idx)
        c.fill = sum_header_fill
        c.font = header_font
        c.alignment = center_align
        c.border = thin_border

    for row_idx, meta in enumerate(MODE_METADATA, 2):
        row_data = [
            meta["game_mode"],
            meta["mode_name_th"],
            meta["count"],
            meta["cefr_range"],
            meta["skills_tested"],
            meta["sample_item"]
        ]
        ws_mode.append(row_data)
        ws_mode.row_dimensions[row_idx].height = 26
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(mode_headers) + 1):
            cell = ws_mode.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border
            if col_idx in [1, 3, 4]:
                cell.font = id_font if col_idx == 3 else regular_font
                cell.alignment = center_align
            else:
                cell.font = regular_font
                cell.alignment = left_align

    ws_mode.column_dimensions["A"].width = 20
    ws_mode.column_dimensions["B"].width = 32
    ws_mode.column_dimensions["C"].width = 12
    ws_mode.column_dimensions["D"].width = 16
    ws_mode.column_dimensions["E"].width = 45
    ws_mode.column_dimensions["F"].width = 45

    # --- Sheet 3: CEFR_Distribution ---
    ws_cefr = wb.create_sheet(title="CEFR_Distribution")
    ws_cefr.views.sheetView[0].showGridLines = True

    cefr_headers = ["difficulty_level", "cefr_equivalent", "toeic_equivalent", "ielts_equivalent", "count", "percentage", "description"]
    ws_cefr.append(cefr_headers)
    ws_cefr.row_dimensions[1].height = 28

    for col_idx in range(1, len(cefr_headers) + 1):
        c = ws_cefr.cell(row=1, column=col_idx)
        c.fill = sum_header_fill
        c.font = header_font
        c.alignment = center_align
        c.border = thin_border

    for row_idx, meta in enumerate(CEFR_METADATA, 2):
        row_data = [
            meta["difficulty_level"],
            meta["cefr_equivalent"],
            meta["toeic_equivalent"],
            meta["ielts_equivalent"],
            meta["count"],
            meta["percentage"],
            meta["description"]
        ]
        ws_cefr.append(row_data)
        ws_cefr.row_dimensions[row_idx].height = 26
        fill = zebra_fill if row_idx % 2 == 0 else white_fill

        for col_idx in range(1, len(cefr_headers) + 1):
            cell = ws_cefr.cell(row=row_idx, column=col_idx)
            cell.fill = fill
            cell.border = thin_border
            if col_idx in [1, 3, 4, 5, 6]:
                cell.font = regular_font
                cell.alignment = center_align
            else:
                cell.font = regular_font
                cell.alignment = left_align

    ws_cefr.column_dimensions["A"].width = 18
    ws_cefr.column_dimensions["B"].width = 38
    ws_cefr.column_dimensions["C"].width = 20
    ws_cefr.column_dimensions["D"].width = 18
    ws_cefr.column_dimensions["E"].width = 12
    ws_cefr.column_dimensions["F"].width = 14
    ws_cefr.column_dimensions["G"].width = 55

    excel_path = os.path.join(data_dir, "English_MasterData.xlsx")
    wb.save(excel_path)
    print(f"SUCCESS Saved Excel: {excel_path}")
    print(f"SUCCESS: All 400 English Proficiency questions generated and verified perfectly!")

if __name__ == "__main__":
    main()
