#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apply the logo_alt review export:  python tools/review/apply_logo_alt.py C:/path/logo_alt_review.json
verdict 'keep' / none -> unchanged;  'a0'..'a3' -> replace the logo with that alternative;  'bad' -> remove the brand
(removed rows go to logo_rejected.json). Replaced logos get new palette + zoom (auto) and logo_source recorded.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "expansion"))
EXP = os.path.join(ROOT, "data", "expansion")


def is_mono(h):
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    mx = max(r, g, b)
    return (mx - min(r, g, b)) <= 15 or (mx and (mx - min(r, g, b)) / mx < 0.10)


def main():
    from merge_logos_world import auto_zoom
    from fetch_wikidata_expansion import svg_palette
    ver = {x["id"]: x for x in json.load(open(sys.argv[1], encoding="utf-8"))}
    cp = os.path.join(EXP, "logo_candidates.json")
    rows = json.load(open(cp, encoding="utf-8"))
    alts = json.load(open(os.path.join(EXP, "logo_alternatives.json"), encoding="utf-8"))
    rp = os.path.join(EXP, "logo_rejected.json")
    rej = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else []
    keep, changed, removed = [], 0, 0
    for r in rows:
        v = (ver.get(r["id"]) or {}).get("verdict", "")
        if v == "bad":
            rej.append({**r, "review_note": "removed in alternatives review"}); removed += 1
            continue
        m = re.fullmatch(r"a(\d)", v or "")
        if m:
            a = alts[r["id"]]["alts"][int(m.group(1))]
            r.setdefault("logo_url_before_alt", r["logo_url"])
            if a["source"] == "Simple Icons":
                hexc = a["hex"]
                r.update({"logo_url": f"https://cdn.simpleicons.org/{a['slug']}/{hexc.lstrip('#')}", "logo_local": f"data/expansion/logo_assets/{a['slug']}.svg",
                          "logo_mime": "image/svg+xml", "color_palette": hexc, "is_color_playable": not is_mono(hexc),
                          "zoom_config": {"zoom_level": 2.0, "focus_x": 50, "focus_y": 50}, "zoom_source": "icon",
                          "license": "CC0 (Simple Icons)", "attribution": "Simple Icons contributors; trademark of the brand owner",
                          "commons_page": a["page"], "logo_source": "simple-icons"})
            else:
                pal = svg_palette(a["url"]) if a["url"].lower().endswith(".svg") else []
                r.update({"logo_url": a["url"], "logo_mime": "image/svg+xml" if a["url"].lower().endswith(".svg") else "image/png",
                          "color_palette": ", ".join(pal), "is_color_playable": bool(pal) and not all(is_mono(c) for c in pal),
                          "license": a["license"], "commons_page": a["page"], "logo_source": a["source"]})
                z = auto_zoom(r)
                if z:
                    r["zoom_config"] = z; r["zoom_source"] = "auto"
            changed += 1
        keep.append(r)
    json.dump(keep, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rej, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"replaced {changed}, removed {removed}, total now {len(keep)}")


if __name__ == "__main__":
    main()
