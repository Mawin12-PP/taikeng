#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apply a human review export (from data/expansion/review/*.html) to a candidates file.

  python tools/review/apply_review.py place   C:/path/landmarks_review.json
  python tools/review/apply_review.py music   C:/path/music_review.json
  python tools/review/apply_review.py logo    C:/path/logos_review.json
  python tools/review/apply_review.py picture C:/path/pictures_review.json

verdict 'bad' -> removed from <kind>_candidates.json and appended to <kind>_rejected.json (kept, never deleted)
verdict 'ok' / none -> kept. A backup <kind>_candidates.before_review.json is written once.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(os.path.dirname(os.path.dirname(HERE)), "data", "expansion")
KEY = {"place": "code", "music": "track_id", "logo": "id", "picture": "image_id"}


def main():
    kind, rev = sys.argv[1], sys.argv[2]
    only_ok = "--only-ok" in sys.argv  # rows without a verdict are removed too (keep verdict 'ok' only)
    key = KEY[kind]
    cp = os.path.join(EXP, f"{kind}_candidates.json")
    bk = os.path.join(EXP, f"{kind}_candidates.before_review.json")
    if not os.path.exists(bk):
        shutil.copy(cp, bk)
    rows = json.load(open(cp, encoding="utf-8"))
    verdicts = {x["id"]: x for x in json.load(open(rev, encoding="utf-8"))}
    rp = os.path.join(EXP, f"{kind}_rejected.json")
    rejected = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else []
    have = {r[key] for r in rejected}
    keep = []
    for r in rows:
        v = verdicts.get(r[key], {})
        if v.get("verdict") == "bad" or (only_ok and v.get("verdict") != "ok"):
            if r[key] not in have:
                rejected.append({**r, "review_note": v.get("note", "")})
        else:
            keep.append(r)
    json.dump(keep, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rejected, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{kind}: kept {len(keep)}, rejected total {len(rejected)} (this review removed {len(rows) - len(keep)})")


if __name__ == "__main__":
    main()
