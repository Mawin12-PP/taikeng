#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Review page for clearer-logo alternatives:  data/expansion/review/logo_alt.html
Only NEWLY found logos (batch 'world') that look like a text-only wordmark AND have at least one alternative.
Per card choose: keep current / use alternative 1..4 / remove. Export -> apply with tools/review/apply_logo_alt.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_review_pages as brp  # noqa: E402

EXP = brp.EXP


def main():
    rows = {r["id"]: r for r in json.load(open(os.path.join(EXP, "logo_candidates.json"), encoding="utf-8"))}
    alts = json.load(open(os.path.join(EXP, "logo_alternatives.json"), encoding="utf-8"))
    data = []
    for lid, a in alts.items():
        r = rows.get(lid)
        if not r or a["batch"] != "world" or not a["wordmark"] or not a["alts"]:
            continue
        data.append({"id": lid, "name": r["brand_name"], "th": r.get("name_th", ""), "cat": r["category"], "why": a["why"],
                     "cur": r["logo_url"], "alts": [{"thumb": x["thumb"], "src": x["source"], "file": x["file"], "lic": x["license"], "page": x.get("page", ""), "asp": x["aspect"]} for x in a["alts"]]})
    data.sort(key=lambda d: d["name"])
    controls = ('<input id="q" placeholder="search brand" size="22">'
                '<select id="vf"><option value="">all</option><option value="none">not decided</option><option value="keep">keep current</option><option value="alt">use alternative</option><option value="bad">remove</option></select>')
    filt = """const q=document.getElementById('q').value.toLowerCase(),vf=document.getElementById('vf').value;
const v=(V[x.id]||{}).v||'';
if(q&&!(x.name+' '+x.th).toLowerCase().includes(q))return false;
if(vf==='none'&&v)return false;if(vf==='keep'&&v!=='keep')return false;if(vf==='bad'&&v!=='bad')return false;if(vf==='alt'&&!/^a\\d$/.test(v))return false;return true;"""
    card = """const o=V[x.id]||{};const v=o.v||'';
const box=(src,label,key,extra)=>`<div style="text-align:center;cursor:pointer;border:2px solid ${v===key?'var(--ok)':'var(--line)'};border-radius:10px;padding:4px;background:#fff" onclick="setV('${x.id}','${key}')">
<div style="height:110px;display:flex;align-items:center;justify-content:center"><img loading="lazy" referrerpolicy="no-referrer" src="${esc(src)}" style="max-width:100%;max-height:100%;object-fit:contain" onerror="this.parentNode.textContent='failed'"></div>
<div style="font-size:11px;color:#555;line-height:1.3">${label}${extra||''}</div></div>`;
return `<div class="card v-${v==='bad'?'bad':v?'ok':''}"><div class="body"><div class="t1">${esc(x.name)}${x.th?' / '+esc(x.th):''}</div>
<div class="t2">${esc(x.cat)} &middot; current is text-only: ${esc(x.why.join(', '))}</div>
<div style="display:grid;grid-template-columns:repeat(${Math.min(3,x.alts.length+1)},1fr);gap:6px">
${box(x.cur,'<b>keep current</b>','keep','')}
${x.alts.map((a,i)=>box(a.thumb,'<b>use #'+(i+1)+'</b> '+esc(a.src)+'<br>'+esc(a.file.slice(0,34)),'a'+i,'<br><a target="_blank" href="'+esc(a.page)+'" onclick="event.stopPropagation()">source</a> '+esc(a.lic.slice(0,22)))).join('')}
</div></div>
<div class="act"><button class="n ${v==='bad'?'on':''}" onclick="setV('${x.id}','bad')">Remove this brand</button></div>
<input class="note" placeholder="note" value="${esc(o.n||'')}" onchange="setN('${x.id}',this.value)"></div>`;"""
    os.makedirs(brp.OUT, exist_ok=True)
    p = os.path.join(brp.OUT, "logo_alt.html")
    open(p, "w", encoding="utf-8").write(brp.page("Clearer logo alternatives (new brands only)", "logo_alt", data, controls, card, filt))
    print("wrote", p, len(data), "brands")


if __name__ == "__main__":
    main()
