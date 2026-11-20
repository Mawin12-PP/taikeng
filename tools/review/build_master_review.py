#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Review pages for the EXISTING master data (picture reveal / logo / landmark). Music uses build_music_player.py --master.

  python tools/review/build_master_review.py
-> data/expansion/review/master_pictures.html, master_logos.html, master_landmarks.html

Every card: image + answer + what the automatic audit found (sorted worst first). The human marks Correct / Wrong
(+ optional note, e.g. the right name). Export -> python tools/review/apply_master_review.py <kind> <export.json>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_review_pages as b  # noqa: E402

ROOT = b.ROOT
DATA = os.path.join(ROOT, "data")
AUD = os.path.join(DATA, "expansion", "audit")
KIND_KEY = {"pictures": "picture", "logos": "logo", "landmarks": "landmark"}
SEV = {"high": 0, "mid": 1, "low": 2, "ok": 3}

CTRL = ('<input id="q" placeholder="ค้นหา ชื่อ / หมวด" size="24">'
        '<select id="sf"><option value="">ทุกระดับ</option><option value="high">ต้องดู (high)</option><option value="mid">น่าสงสัย (mid)</option>'
        '<option value="low">เล็กน้อย (low)</option><option value="ok">ไม่พบปัญหา (ok)</option></select>'
        '<select id="cf"><option value="">ทุกหมวด</option>__CATS__</select>'
        '<select id="vf"><option value="none">ยังไม่คัด</option><option value="">ทั้งหมด</option><option value="ok">ถูก</option><option value="bad">ผิด/เอาออก</option></select>')
FILT = """const q=document.getElementById('q').value.toLowerCase(),sf=document.getElementById('sf').value,cf=document.getElementById('cf').value,vf=document.getElementById('vf').value;
const v=(V[x.id]||{}).v||'';if(sf&&x.sev!==sf)return false;if(cf&&x.cat!==cf)return false;
if(q&&!(x.name+' '+x.cat+' '+(x.alias||'')+' '+x.id).toLowerCase().includes(q))return false;
if(vf==='none'&&v)return false;if(vf==='ok'&&v!=='ok')return false;if(vf==='bad'&&v!=='bad')return false;return true;"""
SEVCHIP = """<span class="flag ${x.sev==='high'?'bad':x.sev==='mid'?'warn':'ok'}">${x.sev}</span>"""
ISS = """${x.issues.map(f=>'<div class="flag '+(x.sev==='high'&&x.nbad>0&&x.issues.indexOf(f)<x.nbad?'bad':'warn')+'" style="display:block;white-space:normal">'+esc(f)+'</div>').join('')}"""
ACT = b.ACT.replace("__OK__", "ถูก").replace(">Wrong<", ">ผิด / เอาออก<").replace("(what is wrong)", "โน้ต (เช่น ชื่อที่ถูกต้อง)")


REPL = {}
_rp = os.path.join(AUD, "master_replacements.json")
if os.path.exists(_rp):
    REPL = json.load(open(_rp, encoding="utf-8"))
PROP = ("${x.prop?'<div class=\"img\" style=\"background:#fff;border:2px dashed var(--acc)\"><img loading=\"lazy\" referrerpolicy=\"no-referrer\" src=\"'+esc(x.prop.url)+'\" style=\"object-fit:contain\"></div>"
        "<div class=\"row\"><b>รูปที่เสนอใหม่ (กด ถูก = ใช้รูปนี้แทนรูปที่เสีย):</b> '+esc(x.prop.label)+' · '+esc(x.prop.file)+' · '+esc(x.prop.source)+'</div>':''}")


def build(kind, title, rows, card):
    for r in rows:
        r["prop"] = REPL.get(KIND_KEY[kind], {}).get(r["id"])
    card = card.replace('<div class="body">', '<div class="body">' + PROP, 1)
    cats = sorted({r["cat"] for r in rows})
    rows.sort(key=lambda r: (SEV[r["sev"]], r["cat"], r["name"]))
    controls = CTRL.replace("__CATS__", "".join("<option>%s</option>" % c for c in cats))
    os.makedirs(b.OUT, exist_ok=True)
    p = os.path.join(b.OUT, "master_%s.html" % kind)
    open(p, "w", encoding="utf-8").write(b.page(title, "master_" + kind, rows, controls, card, FILT))
    print("wrote", p, len(rows), {s: sum(1 for r in rows if r["sev"] == s) for s in SEV})


def pictures():
    P = json.load(open(os.path.join(DATA, "Picture_MasterData.json"), encoding="utf-8"))
    A = json.load(open(os.path.join(AUD, "picture_master_audit.json"), encoding="utf-8"))
    rows = []
    for r in P:
        a = A[r["image_id"]]
        rows.append({"id": r["image_id"], "name": r["answer_name"], "cat": r["category"], "alias": r.get("accept_aliases", ""),
                     "img": r["image_url"], "hint": r.get("hint", ""), "sev": a["sev"], "issues": a["issues"],
                     "nbad": sum(1 for i in a["issues"] if "เปิดไม่ได้" in i or "ไม่มีใน Commons" in i or "ใช้รูปเดียวกัน" in i),
                     "file": a["file"], "cats": a["cats"], "play": bool(r.get("is_playable"))})
    card = ("""const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div class="img"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" style="object-fit:contain" onerror="this.parentNode.textContent='รูปโหลดไม่ขึ้น'"></div>
<div class="body"><div class="t1">${esc(x.name)}</div><div class="t2">${esc(x.cat)} &middot; ${x.play?'เล่นได้ใน master':'ปิดไว้ใน master'}</div>
<div class="row"><b>คำตอบที่รับ:</b> ${esc(x.alias)}</div><div class="clue"><b>คำใบ้:</b> ${esc(x.hint)}</div>
""" + SEVCHIP + ISS + """<details><summary>ไฟล์ / หมวดใน Commons</summary>${esc(x.file)}<br>${esc((x.cats||[]).join(' · '))}</details></div>""" + ACT)
    build("pictures", "Picture Reveal — เช็กข้อมูลเดิม", rows, card)


def logos():
    L = json.load(open(os.path.join(DATA, "Logo_MasterData.json"), encoding="utf-8"))
    A = json.load(open(os.path.join(AUD, "logo_master_audit.json"), encoding="utf-8"))
    rows = []
    for r in L:
        a = A[r["id"]]
        zc = r.get("zoom_config") or {}
        rows.append({"id": r["id"], "name": r["brand_name"], "cat": r["category"], "alias": "", "img": r["logo_url"],
                     "sev": a["sev"], "issues": a["issues"], "nbad": sum(1 for i in a["issues"] if "เปิดไม่ได้" in i or "ไม่มีใน Commons" in i or "ซ้ำ" in i),
                     "z": zc.get("zoom_level", 2), "fx": zc.get("focus_x", 50), "fy": zc.get("focus_y", 50), "file": a["file"]})
    card = ("""const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div style="display:grid;grid-template-columns:1fr 1fr;gap:1px;background:var(--line)">
<div class="img" style="background:#fff;aspect-ratio:1"><img style="object-fit:contain;padding:8px" loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" onerror="this.parentNode.textContent='โลโก้โหลดไม่ขึ้น'"></div>
<div class="img" style="background:#fff;aspect-ratio:1;overflow:hidden"><img style="object-fit:contain;transform:scale(${x.z});transform-origin:${x.fx}% ${x.fy}%" loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}"></div></div>
<div class="body"><div class="t1">${esc(x.name)}</div><div class="t2">${esc(x.cat)} &middot; ซูม x${x.z} ที่ ${x.fx}%, ${x.fy}% (กล่องขวา = ที่เกมโชว์)</div>
""" + SEVCHIP + ISS + """<div class="row">${esc(x.file)}</div></div>""" + ACT)
    build("logos", "Logo — เช็กข้อมูลเดิม", rows, card)


def landmarks():
    G = json.load(open(os.path.join(DATA, "Geography_MasterData.json"), encoding="utf-8"))
    A = json.load(open(os.path.join(AUD, "landmark_master_audit.json"), encoding="utf-8"))
    rows = []
    for g in G:
        if g["type"] not in ("thai_landmark", "world_landmark"):
            continue
        a = A[g["code"]]
        diff = next((t for t in g.get("tags", []) if t.endswith("-diff")), "")
        rows.append({"id": g["code"], "name": g["name_th"] + " / " + g["name_en"], "cat": "ไทย" if g["type"] == "thai_landmark" else "ต่างประเทศ",
                     "alias": "", "img": g["media_urls"].get("photo") or "", "sev": a["sev"], "issues": a["issues"],
                     "nbad": sum(1 for i in a["issues"] if "เปิดไม่ได้" in i or "ไม่มี" in i or "ซ้ำ" in i or "เดียวกัน" in i),
                     "region": g.get("region", ""), "lat": g["latitude"], "lon": g["longitude"], "diff": diff,
                     "clue": (g.get("hints") or {}).get("clue") or (g.get("hints") or {}).get("country", "")})
    card = ("""const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div class="img"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" style="object-fit:contain" onerror="this.parentNode.textContent='รูปโหลดไม่ขึ้น'"></div>
<div class="body"><div class="t1">${esc(x.name)}</div><div class="t2">${esc(x.cat)} &middot; ${esc(x.region)} &middot; ${esc(x.diff)||'ไม่มีป้ายความยาก'}</div>
<div class="row">${x.lat}, ${x.lon} (<a target="_blank" href="https://www.google.com/maps?q=${x.lat},${x.lon}">แผนที่</a>)</div>
${x.clue?'<div class="clue"><b>คำใบ้:</b> '+esc(x.clue)+'</div>':''}
""" + SEVCHIP + ISS + """</div>""" + ACT)
    build("landmarks", "Landmark — เช็กข้อมูลเดิม", rows, card)


if __name__ == "__main__":
    pictures(); logos(); landmarks()
