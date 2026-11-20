#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apply the export of fix_images.html:  python tools/review/apply_fix_images.py <fix_images_review.json> [--dry]
  use    -> new image url written to master (picture image_url/is_playable + image-final.json; logo logo_url (+ drop from dead-links);
            landmark media_urls.photo (+ thai-landmark-images.json for Thai places))
  keep   -> nothing
  remove -> row removed from master (appended to data/expansion/master_removed_<kind>.json, backup made once)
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
CFG = {"picture": ("Picture_MasterData.json", "image_id"), "logo": ("Logo_MasterData.json", "id"), "landmark": ("Geography_MasterData.json", "code")}


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def dump(p, d, indent=None):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=indent)


def main():
    ver = jl(sys.argv[1])
    dry = "--dry" in sys.argv
    final_p, dead_p, tl_p = (os.path.join(WEB, n) for n in ("image-final.json", "dead-links.json", "thai-landmark-images.json"))
    final = jl(final_p)
    dead = jl(dead_p)
    tl = jl(tl_p)
    for kind, (fname, key) in CFG.items():
        vs = {v["id"]: v for v in ver if v["kind"] == kind}
        if not vs:
            continue
        path = os.path.join(DATA, fname)
        raw = open(path, encoding="utf-8").read()
        indent = 1 if raw.startswith("[\n ") and not raw.startswith("[\n  ") else (2 if raw.startswith("[\n  ") else None)
        rows = json.loads(raw)
        keep, removed, used = [], [], 0
        for r in rows:
            v = vs.get(r.get(key))
            if v and v["verdict"] == "remove":
                removed.append({**r, "review_note": v.get("note", "")})
                if kind == "picture":
                    final["pictures"].pop(r[key], None)
                continue
            if v and v["verdict"] == "use" and v.get("url"):
                u = v["url"]
                used += 1
                if kind == "picture":
                    r["image_url"] = u; r["is_playable"] = True; r["is_photo_verified"] = True
                    final["pictures"][r[key]] = u
                elif kind == "logo":
                    r["logo_url"] = u
                    dead = [d for d in dead if not (d.get("pack") == "logos" and d.get("id") == r[key])]
                else:
                    r.setdefault("media_urls", {})["photo"] = u
                    if r["type"] == "thai_landmark":
                        tl[r[key]] = u
            keep.append(r)
        print(kind, "used", used, "removed", len(removed), "kept-as-is", sum(1 for v in vs.values() if v["verdict"] == "keep"))
        if dry:
            continue
        bk = path.replace(".json", ".backup_pre_fix.json")
        if not os.path.exists(bk):
            shutil.copy(path, bk)
        dump(path, keep, indent)
        if removed:
            rp = os.path.join(EXP, "master_removed_%s.json" % kind)
            dump(rp, (jl(rp) if os.path.exists(rp) else []) + removed, 1)
    if not dry:
        dump(final_p, final, 1)
        dump(dead_p, dead, 1)
        dump(tl_p, tl, 1)


if __name__ == "__main__":
    main()
