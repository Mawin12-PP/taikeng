#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apply review_export.json from data/expansion/review/review.html (built by tools/build_review_html.py).

  python tools/review/apply_review_export.py <review_export.json> [--dry]

comment 'เอาออก' -> row removed from the master (appended to data/expansion/master_removed_<kind>.json,
                    overrides in image-final / thai-landmark-images / dead-links dropped)
otherwise        -> new name / name_en / image applied through media_review_server.save_item
                    (image downloaded to taikeng-web/public/img/fix/<kind>/, xlsx + overrides kept in sync)
Other comments are printed. Afterwards: cd taikeng-web && npm.cmd run data
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import media_review_server as S  # noqa: E402

REMOVE = "เอาออก"
KEY = {"picture": "image_id", "logo": "id", "landmark": "code"}


def remove_rows(kind, ids, dry):
    path = S.master_path(kind)
    indent = S.detect_indent(path)
    rows = S.rj(path)
    gone = [r for r in rows if r.get(KEY[kind]) in ids]
    keep = [r for r in rows if r.get(KEY[kind]) not in ids]
    missing = ids - {r[KEY[kind]] for r in gone}
    print(f"{kind}: remove {len(gone)}" + (f", not found {sorted(missing)}" if missing else ""))
    if dry or not gone:
        return
    S.backup(path)
    S.wj(path, keep, indent)
    rp = os.path.join(S.DATA, "expansion", f"master_removed_{kind}.json")
    old = S.rj(rp, []) or []
    S.wj(rp, old + [{**r, "review_note": REMOVE, "review_tags": []} for r in gone], 1)
    fp = os.path.join(S.WEB, "scripts", "image-final.json")
    fin = S.rj(fp, {}) or {}
    if kind == "picture" and any(fin.get("pictures", {}).pop(i, None) for i in list(ids)):
        S.wj(fp, fin, 1)
    if kind == "landmark":
        tp = os.path.join(S.WEB, "scripts", "thai-landmark-images.json")
        th = S.rj(tp, {}) or {}
        if any(th.pop(i, None) for i in list(ids)):
            S.wj(tp, th, 1)
    pack = {"picture": "pictures", "logo": "logos", "landmark": "landmarks"}[kind]
    for i in ids:
        S.clear_dead(pack, i)
    prog = S.rj(S.PROGRESS, {}) or {}
    for i in ids:
        prog.get(kind, {}).pop(i, None)
    S.wj(S.PROGRESS, prog, 1)


def main():
    exp = S.rj(sys.argv[1])
    dry = "--dry" in sys.argv
    rm = {"landmark": set(), "logo": set(), "picture": set()}
    fails = []
    done = 0
    for e in exp["edits"]:
        c = (e.get("comment") or "").strip()
        if c == REMOVE:
            rm[e["set"]].add(e["id"])
            continue
        if c:
            print("  NOTE", e["set"], e["id"], c)
        body = {"set": e["set"], "id": e["id"], "name": e.get("new_name") or "", "name2": e.get("new_name_en") or "",
                "image_url": e.get("new_image_url") or ""}
        if dry:
            done += 1
            continue
        for a in range(3):
            try:
                S.save_item(body)
                done += 1
                break
            except Exception as ex:
                err = str(ex)[:100]
                time.sleep(3 * (a + 1))
        else:
            fails.append((e["set"], e["id"], e.get("new_image_url"), err))
    print("edits applied", done, "failed", len(fails))
    for f in fails:
        print("  FAIL", *f)
    for k, ids in rm.items():
        remove_rows(k, ids, dry)
    if dry:
        print("(dry run, nothing written)")


if __name__ == "__main__":
    main()
