#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apply a human review export of the EXISTING master data (pages from build_master_review.py / music_master_player.html).

  python tools/review/apply_master_review.py music     <music_review.json>      [--dry]
  python tools/review/apply_master_review.py picture   <master_pictures_review.json> [--dry]
  python tools/review/apply_master_review.py logo      <master_logos_review.json>    [--dry]
  python tools/review/apply_master_review.py landmark  <master_landmarks_review.json> [--dry]

verdict 'bad'  -> row removed from the master (a backup data/<name>.backup_pre_review.json is written once,
                  removed rows are appended to data/expansion/master_removed_<kind>.json)
verdict 'ok'   -> kept. If the page showed a proposed replacement image (audit/master_replacements.json), it is applied:
                  picture  -> lenlearn-web/scripts/image-final.json + master image_url/is_playable
                  logo     -> master logo_url (+ drops the id from scripts/dead-links.json)
                  landmark -> master media_urls.photo (+ scripts/thai-landmark-images.json for Thai places)
Notes are printed (they are free text: fix names etc. by hand or ask Claude).
Afterwards: cd lenlearn-web && npm.cmd run data
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "data")
EXP = os.path.join(DATA, "expansion")
WEB = os.path.join(ROOT, "lenlearn-web", "scripts")
REPL = json.load(open(os.path.join(EXP, "audit", "master_replacements.json"), encoding="utf-8")) if os.path.exists(os.path.join(EXP, "audit", "master_replacements.json")) else {}

CFG = {
    "music": ("Music_MasterData.json", "track_id", "music"),
    "picture": ("Picture_MasterData.json", "image_id", "picture"),
    "logo": ("Logo_MasterData.json", "id", "logo"),
    "landmark": ("Geography_MasterData.json", "code", "landmark"),
}


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def dump(p, d, indent=None):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=indent)


def main():
    kind, rev = sys.argv[1], sys.argv[2]
    dry = "--dry" in sys.argv
    fname, key, rk = CFG[kind]
    path = os.path.join(DATA, fname)
    raw = open(path, encoding="utf-8").read()
    indent = 1 if raw.startswith("[\n ") and not raw.startswith("[\n  ") else (2 if raw.startswith("[\n  ") else None)
    rows = json.loads(raw)
    bk = path.replace(".json", ".backup_pre_review.json")
    if not dry and not os.path.exists(bk):
        shutil.copy(path, bk)
    ver = {x["id"]: x for x in jl(rev)}
    removed, keep, applied, notes, fixes = [], [], 0, [], []
    final_p = os.path.join(WEB, "image-final.json")
    dead_p = os.path.join(WEB, "dead-links.json")
    tl_p = os.path.join(WEB, "thai-landmark-images.json")
    final = jl(final_p) if os.path.exists(final_p) else {"pictures": {}, "landmarks": {}}
    dead = jl(dead_p) if os.path.exists(dead_p) else []
    tl = jl(tl_p) if os.path.exists(tl_p) else {}
    for r in rows:
        i = r.get(key)
        v = ver.get(i)
        if kind == "landmark" and r.get("type") not in ("thai_landmark", "world_landmark"):
            keep.append(r); continue
        if not v:
            keep.append(r); continue
        if v.get("note") or v.get("tags"):
            notes.append((i, v["verdict"], v.get("tags", []), v.get("note", "")))
        if v["verdict"] == "fix":
            fixes.append({"id": i, "name": r.get("answer_name") or r.get("brand_name") or r.get("title"), "tags": v.get("tags", []), "note": v.get("note", "")})
            keep.append(r); continue
        if v["verdict"] == "bad":
            removed.append({**r, "review_note": v.get("note", ""), "review_tags": v.get("tags", [])})
            if kind == "picture":
                final["pictures"].pop(i, None)
            continue
        prop = REPL.get(rk, {}).get(i)
        if v["verdict"] == "ok" and prop:
            u = prop["url"]
            applied += 1
            if kind == "picture":
                r["image_url"] = u; r["is_playable"] = True; r["is_photo_verified"] = True
                final["pictures"][i] = u
            elif kind == "logo":
                r["logo_url"] = u
                dead = [d for d in dead if not (d.get("pack") == "logos" and d.get("id") == i)]
            elif kind == "landmark":
                r.setdefault("media_urls", {})["photo"] = u
                if r["type"] == "thai_landmark":
                    tl[i] = u
        keep.append(r)
    print(f"{kind}: kept {len(keep)}, removed {len(removed)}, replacement images applied {applied}, notes {len(notes)}")
    for n in notes:
        print("  NOTE", n)
    if dry:
        print("(dry run, nothing written)")
        return
    dump(path, keep, indent)
    rp = os.path.join(EXP, f"master_removed_{kind}.json")
    old = jl(rp) if os.path.exists(rp) else []
    dump(rp, old + removed, 1)
    if fixes:
        fp = os.path.join(EXP, f"master_fix_{kind}.json")
        dump(fp, (jl(fp) if os.path.exists(fp) else []) + fixes, 1)
        print("fix list ->", fp, len(fixes))
    if kind == "picture":
        dump(final_p, final, 1)
    if kind == "logo":
        dump(dead_p, dead, 1)
    if kind == "landmark":
        dump(tl_p, tl, 1)


if __name__ == "__main__":
    main()
