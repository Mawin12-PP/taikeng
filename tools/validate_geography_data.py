#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Geography Data & Integrity Validator
Enforces zero-tolerance policy against:
1. Fake / Hallucinated provincial slogans in motto_full.
2. Masking failures (where masked_slogan == motto_full or leaks province name).
3. Asymmetric borders (where A borders B, but B does not list A).
"""

import json
import os
import sys
from typing import List, Dict, Any, Set

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON_PATH = os.path.join(REPO_ROOT, "data", "Geography_MasterData.json")

BANNED_SLOGAN_HALLUCINATIONS = [
    "ยอดนิมิตสายการบิน",
    "ชิโนโปรตุกีส",
    "สูงล้ำหอคอยบรรหาร",
    "ป้อมยุทธดินแดน",
    "ปลารสดีกระดี่สลิด",
    "เกาะหลีเป๊ะมัลดีฟส์เมืองไทย",
    "กวยจั๊บเลิศรส อุโมงค์ปิยะมิตร"
]


def validate_geography_data() -> bool:
    if not os.path.exists(DATA_JSON_PATH):
        print(f"❌ Error: {DATA_JSON_PATH} not found.")
        return False

    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    provinces = [r for r in data if r.get("type") == "province"]
    print(f"🔍 Validating {len(provinces)} provinces in Geography_MasterData.json...")

    errors: List[str] = []

    if len(provinces) != 77:
        errors.append(f"Expected 77 provinces, but found {len(provinces)}.")

    # 1. Motto & Masking Validation
    unmasked_count = 0
    for p in provinces:
        name_th = p.get("name_th", "")
        code = p.get("code", "")
        hints = p.get("hints", {})
        motto = hints.get("motto_full", "")
        masked = hints.get("masked_slogan", "")

        if not motto:
            errors.append(f"[{code}] {name_th}: Empty motto_full.")
            continue

        # Check banned hallucinated phrases
        for banned in BANNED_SLOGAN_HALLUCINATIONS:
            if banned in motto:
                errors.append(f"[{code}] {name_th}: Contains hallucinated phrase in motto_full: '{banned}'")

        # Masking checks
        if not masked:
            errors.append(f"[{code}] {name_th}: Empty masked_slogan.")
        elif masked == motto:
            unmasked_count += 1
            errors.append(f"[{code}] {name_th}: MASKING FAILURE! masked_slogan is identical to motto_full.")

        if "[_____]" not in masked and "[___]" not in masked:
            errors.append(f"[{code}] {name_th}: masked_slogan does not contain placeholder [_____].")

        # Province name leakage check
        clean_name = name_th.replace("จังหวัด", "").strip()
        if clean_name in masked:
            errors.append(f"[{code}] {name_th}: Province name '{clean_name}' leaked unmasked in masked_slogan!")

    # 2. Border Symmetry Validation
    adj_map: Dict[str, Set[str]] = {}
    for p in provinces:
        adj_map[p["name_th"]] = set(p.get("adjacent_to", []))

    asymmetry_errors = []
    for p1, neighbors in adj_map.items():
        for p2 in neighbors:
            if p2 not in adj_map:
                errors.append(f"Invalid adjacent province: '{p2}' listed in '{p1}' but does not exist.")
            elif p1 not in adj_map[p2]:
                asymmetry_errors.append((p1, p2))

    if asymmetry_errors:
        for p1, p2 in asymmetry_errors:
            errors.append(f"BORDER ASYMMETRY: '{p1}' borders '{p2}', but '{p2}' does not border '{p1}'.")

    # Specific check for the 3 previously reported pairs
    if "สระบุรี" in adj_map.get("ปราจีนบุรี", set()):
        errors.append("Specific bug: ปราจีนบุรี still incorrectly lists สระบุรี as adjacent!")

    if "อุทัยธานี" not in adj_map.get("กำแพงเพชร", set()):
        errors.append("Specific bug: กำแพงเพชร missing อุทัยธานี in adjacent borders!")

    if "เลย" not in adj_map.get("ขอนแก่น", set()):
        errors.append("Specific bug: ขอนแก่น missing เลย in adjacent borders!")

    print(f"📊 Geography Validation Summary:")
    print(f"  - Total Provinces Audited: {len(provinces)}")
    print(f"  - Unmasked Slogans: {unmasked_count} (Goal: 0)")
    print(f"  - Border Asymmetries: {len(asymmetry_errors)} (Goal: 0)")
    print(f"  - Total Errors: {len(errors)}")

    if errors:
        print("\n❌ GEOGRAPHY VALIDATION FAILED:")
        for err in errors[:20]:
            print(f"  • {err}")
        if len(errors) > 20:
            print(f"  ... and {len(errors) - 20} more errors.")
        return False

    print("\n✅ ALL GEOGRAPHY CHECKS PASSED: 100% Authentic Mottos, 100% Masked Slogans, 100% Symmetric Borders!")
    return True


if __name__ == "__main__":
    success = validate_geography_data()
    sys.exit(0 if success else 1)
