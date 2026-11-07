# -*- coding: utf-8 -*-
"""
Expands English Master Data to exactly 400 questions (50 items per mode x 8 modes).
"""
import json
import os
import re

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(REPO_ROOT, "data")
GEN_PATH = os.path.join(REPO_ROOT, "generators", "generate_english_master.py")

# We will generate 50 questions per mode with rich explanations
