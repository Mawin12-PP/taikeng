# -*- coding: utf-8 -*-
"""Build standalone offline review page: data/expansion/review/review.html (open by double-click, no server).
Edits live in browser localStorage; the Export button downloads review_export.json.
Usage: python tools/build_review_html.py"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import media_review_server as S

OUT = os.path.join(S.DATA, "expansion", "review")
REL = "../../../lenlearn-web/public"

data = {}
for k in ("landmark", "logo", "picture"):
    items = S.load_items(k)
    for it in items:
        it.pop("status", None)
        im = it["image"]
        it["local"] = im.startswith("/")
        it["src"] = (REL + im) if im.startswith("/") else im
    data[k] = items

tpl = open(os.path.join(HERE, "media_review_static.tpl.html"), encoding="utf-8").read()
html = tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
os.makedirs(OUT, exist_ok=True)
p = os.path.join(OUT, "review.html")
open(p, "w", encoding="utf-8").write(html)
print("wrote", p, {k: len(v) for k, v in data.items()})
