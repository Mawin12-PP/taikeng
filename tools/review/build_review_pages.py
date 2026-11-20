#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build offline review pages (single HTML each, open by double-click in Chrome) so a human can re-check candidates.

  python tools/review/build_review_pages.py landmarks|landmarks_new|music|logo|picture
  -> data/expansion/review/<name>.html

Each card has Correct / Wrong buttons + note; verdicts live in localStorage and can be exported as JSON
(then: python tools/review/apply_review.py <kind> <export.json>).
"""
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")
OUT = os.path.join(EXP, "review")

CSS = """
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1b;--mut:#6b6b66;--line:#e2e0da;--ok:#1f8a4c;--bad:#c8382d;--warn:#b7791f;--acc:#2f5fd0}
@media(prefers-color-scheme:dark){:root{--bg:#161615;--card:#212120;--ink:#ecebe6;--mut:#9a9a93;--line:#34342f;--ok:#4cc27d;--bad:#ef6b60;--warn:#e0a84a;--acc:#7aa2ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Tahoma,sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px}
h1{font-size:18px;margin:0 0 8px}.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
input,select,button{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}
button{cursor:pointer}.stat{color:var(--mut);font-size:13px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px;padding:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.card.v-ok{border-color:var(--ok)}.card.v-bad{border-color:var(--bad)}
.img{aspect-ratio:4/3;background:#0002;display:flex;align-items:center;justify-content:center;color:var(--mut);font-size:13px}
.img img{width:100%;height:100%;object-fit:cover;display:block}
.body{padding:12px;display:flex;flex-direction:column;gap:6px;flex:1}
.t1{font-weight:650;font-size:16px}.t2{color:var(--mut);font-size:14px}
.row{font-size:13px;color:var(--mut)}.row b{color:var(--ink);font-weight:600}
.flag{font-size:12px;border-radius:6px;padding:2px 7px;display:inline-block;margin:0 4px 4px 0;border:1px solid var(--line)}
.flag.bad{color:var(--bad);border-color:var(--bad)}.flag.warn{color:var(--warn);border-color:var(--warn)}.flag.ok{color:var(--ok);border-color:var(--ok)}
.clue{background:#8881;border-radius:8px;padding:8px;font-size:14px}
details{font-size:13px;color:var(--mut)}summary{cursor:pointer}
.act{display:flex;gap:8px;padding:10px 12px;border-top:1px solid var(--line)}
.act button{flex:1}.act .y.on{background:var(--ok);color:#fff;border-color:var(--ok)}.act .n.on{background:var(--bad);color:#fff;border-color:var(--bad)}
.note{margin:0 12px 12px;width:calc(100% - 24px)}
a{color:var(--acc)}audio{width:100%;height:34px}
.lv{font-size:13px;white-space:pre-line;background:#8881;border-radius:8px;padding:6px 8px;margin-top:2px}
.lv b{display:block;color:var(--mut);font-weight:600;font-size:12px}
@media(max-width:560px){main{grid-template-columns:1fr;padding:10px}}
"""

JS_COMMON = """
const KEY=PAGE+':verdicts';let V={};try{V=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(V))}catch(e){}}
function setV(id,v){const o=V[id]||{};o.v=(o.v===v?'':v);V[id]=o;save();render()}
function setN(id,t){const o=V[id]||{};o.n=t;V[id]=o;save()}
function exportV(){const rows=Object.entries(V).filter(([k,o])=>o.v||o.n).map(([k,o])=>({id:k,verdict:o.v||'',note:o.n||''}));
const b=new Blob([JSON.stringify(rows,null,1)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=PAGE+'_review.json';a.click()}
function esc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
"""


def page(title, page_id, data, controls, card_js, filter_js):
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{CSS}</style></head><body>
<header><h1>{title}</h1><div class="bar">{controls}<button onclick="exportV()">Export verdicts</button><span class="stat" id="stat"></span></div></header>
<main id="grid"></main>
<script>const PAGE={json.dumps(page_id)};const DATA={blob};{JS_COMMON}
let LIMIT=120;
function render(){{const f=(x)=>{{{filter_js}}};const rows=DATA.filter(f);const shown=rows.slice(0,LIMIT);
const vals=Object.values(V);document.getElementById('stat').textContent=rows.length+' / '+DATA.length+' shown; correct '+vals.filter(o=>o.v==='ok').length+', wrong '+vals.filter(o=>o.v==='bad').length;
document.getElementById('grid').innerHTML=shown.map(x=>{{{card_js}}}).join('')+(rows.length>LIMIT?'<div style="grid-column:1/-1;text-align:center"><button onclick="LIMIT+=120;render()">Show more</button></div>':'')}}
document.querySelectorAll('header input,header select').forEach(e=>e.addEventListener('input',()=>{{LIMIT=120;render()}}));
render();
</script></body></html>"""


ACT = """<div class="act"><button class="y ${v==='ok'?'on':''}" onclick="setV('${x.id}','ok')">__OK__</button><button class="n ${v==='bad'?'on':''}" onclick="setV('${x.id}','bad')">Wrong</button></div>
<input class="note" placeholder="note (what is wrong)" value="${esc(o.n||'')}" onchange="setN('${x.id}',this.value)"></div>`;"""
FLAGS = """${x.bad.map(f=>'<span class="flag bad">'+esc(f)+'</span>').join('')}${x.warn.map(f=>'<span class="flag warn">'+esc(f)+'</span>').join('')}"""


def landmarks(only_new=False):
    rows = json.load(open(os.path.join(EXP, "place_candidates.json"), encoding="utf-8"))
    if only_new:
        rows = [r for r in rows if r.get("batch") == "famous"]
    coords = Counter((round(r["latitude"], 2), round(r["longitude"], 2)) for r in rows)
    data = []
    for r in rows:
        fl = []
        if coords[(round(r["latitude"], 2), round(r["longitude"], 2))] > 1:
            fl.append(["warn", "coordinates shared with another place"])
        if len(r["name_en"]) > 45:
            fl.append(["warn", "long English name"])
        if r.get("name_th_source"):
            fl.append(["warn", "Thai name written by Claude - verify"])
        if r.get("clue_source"):
            fl.append(["warn", "clue written by Claude - verify"])
        if r["type"] == "thai_landmark":
            c = (r.get("hints") or {}).get("clue", "")
            if not (20 <= len(c) <= 140):
                fl.append(["bad", f"clue length {len(c)}"])
            if not (5.4 <= r["latitude"] <= 20.6 and 97.3 <= r["longitude"] <= 105.7):
                fl.append(["bad", "coordinates outside Thailand"])
        data.append({
            "id": r["code"], "type": r["type"], "region": r["region"], "th": r["name_th"], "en": r["name_en"],
            "lat": r["latitude"], "lon": r["longitude"], "qid": r["wikidata_qid"], "img": r["media_urls"]["photo"],
            "clue": (r.get("hints") or {}).get("clue", ""), "country": (r.get("hints") or {}).get("country", ""),
            "ext": (r.get("source_extract_en") or "")[:700], "lic": r.get("license", ""), "attr": re.sub(r"<[^>]+>", "", r.get("attribution", "") or ""),
            "commons": r.get("commons_page", ""), "flags": fl})
    regions = sorted({d["region"] for d in data})
    controls = ('<input id="q" placeholder="search name / region / QID" size="26">'
                '<select id="ty"><option value="">all types</option><option value="thai_landmark">Thai</option><option value="world_landmark">World</option></select>'
                '<select id="rg"><option value="">all regions</option>' + "".join(f"<option>{x}</option>" for x in regions) + '</select>'
                '<select id="vf"><option value="">all verdicts</option><option value="none">not reviewed</option><option value="ok">correct</option><option value="bad">wrong</option><option value="flag">auto-flagged</option></select>')
    filt = """const q=document.getElementById('q').value.toLowerCase(),ty=document.getElementById('ty').value,rg=document.getElementById('rg').value,vf=document.getElementById('vf').value;
const v=(V[x.id]||{}).v||'';
if(ty&&x.type!==ty)return false;if(rg&&x.region!==rg)return false;
if(q&&!(x.th+' '+x.en+' '+x.region+' '+x.qid+' '+x.country).toLowerCase().includes(q))return false;
if(vf==='none'&&v)return false;if(vf==='ok'&&v!=='ok')return false;if(vf==='bad'&&v!=='bad')return false;if(vf==='flag'&&!x.flags.length)return false;return true;"""
    card = """const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div class="img"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" style="object-fit:contain" onerror="this.parentNode.textContent='image failed to load'"></div>
<div class="body"><div class="t1">${esc(x.th)}</div><div class="t2">${esc(x.en)}</div>
<div class="row"><b>${x.type==='thai_landmark'?'Thai':'World'}</b> &middot; ${esc(x.region)}${x.country?' &middot; '+esc(x.country):''} &middot; ${x.lat}, ${x.lon} (<a target="_blank" href="https://www.google.com/maps?q=${x.lat},${x.lon}">map</a>)</div>
${x.clue?'<div class="clue"><b>clue:</b> '+esc(x.clue)+'</div>':''}
${x.flags.map(f=>'<span class="flag '+f[0]+'">'+esc(f[1])+'</span>').join('')}
<div class="row"><a target="_blank" href="https://www.wikidata.org/wiki/${x.qid}">${x.qid}</a> &middot; <a target="_blank" href="${esc(x.commons)}">Commons file</a> &middot; ${esc(x.lic)} &middot; ${esc(x.attr).slice(0,40)}</div>
<details><summary>Wikipedia extract</summary>${esc(x.ext)}</details></div>""" + ACT.replace("__OK__", "Correct")
    os.makedirs(OUT, exist_ok=True)
    name = "landmarks_new" if only_new else "landmarks"
    p = os.path.join(OUT, name + ".html")
    open(p, "w", encoding="utf-8").write(page("Landmark review (new famous batch)" if only_new else "Landmark review", name, data, controls, card, filt))
    print("wrote", p, len(data))


def music():
    rep = json.load(open(os.path.join(EXP, "music_verify_report.json"), encoding="utf-8"))
    cands = {r["track_id"]: r for r in json.load(open(os.path.join(EXP, "music_candidates.json"), encoding="utf-8"))}
    data = []
    for tid, v in rep.items():
        r = cands[tid]
        ls = r.get("lyric_sections") or {}
        data.append({
            "id": tid, "st": v["status"], "bad": v["bad"], "warn": v["warn"], "artist": r["artist"], "title": r["title"],
            "ia": v.get("itunes_artist") or "", "album": v.get("album") or "", "len": v.get("length") or 0, "year": r.get("release_year"),
            "genre": r.get("genre"), "lang": r.get("language"), "audio": r["audio_preview_url"], "cover": r["cover_image_url"],
            "easy": "\n".join((ls.get("easy") or {}).get("lines", [])), "med": "\n".join((ls.get("medium") or {}).get("lines", [])),
            "hard": "\n".join((ls.get("hard") or {}).get("lines", []))})
    order = {"reject": 0, "review": 1, "pass": 2}
    data.sort(key=lambda d: (order[d["st"]], d["artist"], d["title"]))
    controls = ('<input id="q" placeholder="search artist / title / album" size="26">'
                '<select id="sf"><option value="">all auto-status</option><option value="reject">auto-reject</option><option value="review">needs review</option><option value="pass">auto-pass</option></select>'
                '<select id="vf"><option value="">all verdicts</option><option value="none">not reviewed</option><option value="ok">correct</option><option value="bad">wrong</option></select>')
    filt = """const q=document.getElementById('q').value.toLowerCase(),sf=document.getElementById('sf').value,vf=document.getElementById('vf').value;
const v=(V[x.id]||{}).v||'';if(sf&&x.st!==sf)return false;
if(q&&!(x.artist+' '+x.title+' '+x.album+' '+x.ia).toLowerCase().includes(q))return false;
if(vf==='none'&&v)return false;if(vf==='ok'&&v!=='ok')return false;if(vf==='bad'&&v!=='bad')return false;return true;"""
    card = """const o=V[x.id]||{};const v=o.v||'';const m=Math.floor(x.len/60),s=String(x.len%60).padStart(2,'0');
return `<div class="card v-${v}"><div class="img" style="aspect-ratio:2/1"><img loading="lazy" style="width:auto;height:100%" src="${esc(x.cover)}" onerror="this.parentNode.textContent='no cover'"></div>
<div class="body"><div class="t1">${esc(x.title)}</div><div class="t2">${esc(x.artist)}${x.ia&&x.ia!==x.artist?' <span class="flag warn">iTunes credit: '+esc(x.ia)+'</span>':''}</div>
<div class="row">${esc(x.album)} &middot; ${x.year} &middot; ${m}:${s} &middot; ${esc(x.genre)} &middot; ${esc(x.lang)}</div>
<span class="flag ${x.st==='pass'?'ok':x.st==='review'?'warn':'bad'}">auto: ${x.st}</span>
""" + FLAGS + """
<audio controls preload="none" src="${esc(x.audio)}"></audio>
<div class="lv"><b>EASY (chorus)</b>${esc(x.easy)}</div><details><summary>medium / hard</summary><div class="lv"><b>MEDIUM</b>${esc(x.med)}</div><div class="lv"><b>HARD</b>${esc(x.hard)}</div></details></div>""" + ACT.replace("__OK__", "Same song")
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "music.html")
    open(p, "w", encoding="utf-8").write(page("Music review", "music", data, controls, card, filt))
    print("wrote", p, len(data))


NICK = {}
_np = os.path.join(EXP, "celeb_nicknames.json")
if os.path.exists(_np):
    NICK = json.load(open(_np, encoding="utf-8"))


def media(kind):
    """logo / picture review page from <kind>_candidates.json + <kind>_verify_report.json"""
    rows = json.load(open(os.path.join(EXP, f"{kind}_candidates.json"), encoding="utf-8"))
    rep = json.load(open(os.path.join(EXP, f"{kind}_verify_report.json"), encoding="utf-8"))
    data = []
    for r in rows:
        rid = r["id"] if kind == "logo" else r["image_id"]
        v = rep.get(rid, {"status": "review", "bad": [], "warn": ["no verify report"], "types": [], "fame": 0})
        base = {"id": rid, "st": v["status"], "bad": v["bad"], "warn": v["warn"], "types": v.get("types", []), "fame": v.get("fame", 0),
                "qid": r["wikidata_qid"], "lic": r.get("license", ""), "commons": r.get("commons_page", ""), "cat": r["category"]}
        if kind == "logo":
            zc = r.get("zoom_config") or {}
            if not r.get("name_th"):
                base["warn"] = base["warn"] + ["no Thai name yet (will be filled after review)"]
            base.update({"name": r["brand_name"], "th": r.get("name_th", ""), "alias": r.get("accept_aliases", ""), "img": r["logo_url"], "pal": [c for c in re.split(r"[,\s]+", r.get("color_palette") or "") if c.startswith("#")],
                         "play": bool(r.get("is_color_playable")), "z": zc.get("zoom_level", 2), "fx": zc.get("focus_x", 50), "fy": zc.get("focus_y", 50)})
        else:
            if r.get("nickname"):
                nk = NICK.get(r["image_id"], {})
                msg = f"nickname {r['nickname']} [{r.get('nickname_confidence')}] sources: " + ", ".join(f"{k}={'+'.join(v)}" for k, v in nk.get("candidates", {}).items())
                base["warn"] = base["warn"] + [msg]
                base["exth"] = "th-wiki lead: " + nk.get("lead_snippet", "") + " || " + base.get("exth", "")
            base.update({"name": r["answer_name"], "alias": r.get("accept_aliases", ""), "img": r["image_url"], "hint": r.get("hint", ""),
                         "exth": (r.get("source_extract_th") or "")[:300], "exte": (r.get("source_extract_en") or "")[:300], "file": r.get("commons_file", "")})
        data.append(base)
    order = {"reject": 0, "review": 1, "pass": 2}
    data.sort(key=lambda d: (order[d["st"]], d["fame"], d["name"]))
    cats = sorted({d["cat"] for d in data})
    controls = ('<input id="q" placeholder="search name / category / QID" size="26">'
                '<select id="sf"><option value="">all auto-status</option><option value="reject">auto-reject</option><option value="review">needs review</option><option value="pass">auto-pass</option></select>'
                '<select id="cf"><option value="">all categories</option>' + "".join(f"<option>{c}</option>" for c in cats) + '</select>'
                '<select id="vf"><option value="">all verdicts</option><option value="none">not reviewed</option><option value="ok">correct</option><option value="bad">wrong</option></select>')
    filt = """const q=document.getElementById('q').value.toLowerCase(),sf=document.getElementById('sf').value,cf=document.getElementById('cf').value,vf=document.getElementById('vf').value;
const v=(V[x.id]||{}).v||'';if(sf&&x.st!==sf)return false;if(cf&&x.cat!==cf)return false;
if(q&&!(x.name+' '+x.cat+' '+x.qid+' '+(x.alias||'')).toLowerCase().includes(q))return false;
if(vf==='none'&&v)return false;if(vf==='ok'&&v!=='ok')return false;if(vf==='bad'&&v!=='bad')return false;return true;"""
    if kind == "logo":
        card = ("""const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div style="display:grid;grid-template-columns:1fr 1fr;gap:1px;background:var(--line)">
<div class="img" style="background:#fff;aspect-ratio:1"><img style="object-fit:contain;padding:8px" loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" onerror="this.parentNode.textContent='logo failed'"></div>
<div class="img" style="background:#fff;aspect-ratio:1;overflow:hidden"><img style="object-fit:contain;transform:scale(${x.z});transform-origin:${x.fx}% ${x.fy}%" loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}"></div></div>
<div class="body"><div class="t1">${esc(x.name)}${x.th?' / '+esc(x.th):''}</div><div class="t2">${esc(x.cat)} &middot; ${esc(x.types.join(', '))||'type unknown'} &middot; ${x.fame} Wikipedia editions</div>
<div class="row"><b>accepted answers:</b> ${esc(x.alias)}</div>
<div class="row">zoom x${x.z} at ${x.fx}%, ${x.fy}% (right box = what the zoom game shows) &middot; colour game: ${x.play?'yes':'no'}</div>
<div>${x.pal.map(c=>'<span title="'+c+'" style="display:inline-block;width:22px;height:22px;border-radius:5px;margin-right:4px;border:1px solid var(--line);background:'+c+'"></span>').join('')||'<span class="row">no palette</span>'}</div>
""" + FLAGS + """<div class="row"><a target="_blank" href="https://www.wikidata.org/wiki/${x.qid}">${x.qid}</a> &middot; <a target="_blank" href="${esc(x.commons)}">Commons</a> &middot; ${esc(x.lic)}</div></div>""" + ACT.replace("__OK__", "Correct"))
    else:
        card = ("""const o=V[x.id]||{};const v=o.v||'';
return `<div class="card v-${v}"><div class="img"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(x.img)}" style="object-fit:contain" onerror="this.parentNode.textContent='image failed'"></div>
<div class="body"><div class="t1">${esc(x.name)}</div><div class="t2">${esc(x.cat)} &middot; ${esc(x.types.join(', '))||'type unknown'} &middot; ${x.fame} editions</div>
<div class="row"><b>aliases:</b> ${esc(x.alias)}</div><div class="clue"><b>hint:</b> ${esc(x.hint)}</div>
""" + FLAGS + """<div class="row">file: ${esc(x.file)} &middot; <a target="_blank" href="https://www.wikidata.org/wiki/${x.qid}">${x.qid}</a> &middot; <a target="_blank" href="${esc(x.commons)}">Commons</a> &middot; ${esc(x.lic)}</div>
<details><summary>source extract</summary>${esc(x.exth)}<br>${esc(x.exte)}</details></div>""" + ACT.replace("__OK__", "Correct"))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"{kind}s.html")
    open(p, "w", encoding="utf-8").write(page(f"{kind.title()} review", f"{kind}s", data, controls, card, filt))
    print("wrote", p, len(data))


if __name__ == "__main__":
    {"landmarks": landmarks, "landmarks_new": lambda: landmarks(True), "music": music,
     "logo": lambda: media("logo"), "picture": lambda: media("picture")}[sys.argv[1]]()
