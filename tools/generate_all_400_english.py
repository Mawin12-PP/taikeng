# -*- coding: utf-8 -*-
"""
Script to expand English_MasterData to 400 questions (50 per mode across 8 modes).
"""
import os
import json
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(REPO_ROOT, "data")

# Let's inspect existing 80 questions first to ensure we preserve all of them
EXISTING_PATH = os.path.join(DATA_DIR, "English_MasterData.json")
with open(EXISTING_PATH, "r", encoding="utf-8") as f:
    existing_80 = json.load(f)

print(f"Loaded {len(existing_80)} existing English questions.")
