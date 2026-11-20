#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One-at-a-time review page for the EXISTING Picture Reveal master -> data/expansion/review/master_pictures_one.html
Export -> [{id, verdict: keep|ok|fix|bad, tags[], note}] -> python tools/review/apply_master_review.py picture <file>
  keep = รูปเดิมใช้ได้ | ok = ใช้รูปที่เสนอใหม่แทน | fix = เก็บไว้ก่อน แต่ต้องหารูปใหม่ (tags) | bad = เอาออกจากเกม
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data")
AUD = os.path.join(DATA, "expansion", "audit")
SEV = {"high": 0, "mid": 1, "low": 2, "ok": 3}
P = json.load(open(os.path.join(DATA, "Picture_MasterData.json"), encoding="utf-8"))
A = json.load(open(os.path.join(AUD, "picture_master_audit.json"), encoding="utf-8"))
R = json.load(open(os.path.join(AUD, "master_replacements.json"), encoding="utf-8")).get("picture", {})
rows = []
for r in P:
    a = A[r["image_id"]]
    pr = R.get(r["image_id"])
    rows.append({"id": r["image_id"], "name": r["answer_name"], "cat": r["category"], "alias": r.get("accept_aliases", ""),
                 "img": r["image_url"], "hint": r.get("hint", ""), "sev": a["sev"], "issues": a["issues"], "file": a["file"],
                 "play": bool(r.get("is_playable")),
                 "prop": ({"url": pr["url"], "label": pr["label"], "file": pr["file"]} if pr else None)})
rows.sort(key=lambda x: (SEV[x["sev"]], x["cat"], x["name"]))

HTML = r"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Picture master check</title><style>
:root{--bg:#14110f;--panel:#1d1915;--line:#332c25;--ink:#f1e9df;--mut:#a89c8c;--acc:#e9a23b;--ok:#4cc27d;--bad:#ef6b60;--warn:#e0a84a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Tahoma,sans-serif}
button,input{font:inherit;color:inherit}
header{display:flex;gap:10px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);flex-wrap:wrap;position:sticky;top:0;background:#14110fee;z-index:5}
.tab,.btn,.mini{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:var(--panel);cursor:pointer;color:var(--mut)}
.tab.on{background:var(--acc);color:#1a1209;border-color:var(--acc);font-weight:650}
.sp{flex:1}.pill{color:var(--mut);font-size:13px}.prog{width:160px;height:6px;background:var(--line);border-radius:9px;overflow:hidden}.prog>i{display:block;height:100%;background:var(--ok)}
#q{display:grid;grid-template-columns:minmax(300px,1.3fr) 1fr;gap:24px;padding:20px 24px;max-width:1250px;margin:0 auto}
@media(max-width:820px){#q{grid-template-columns:1fr;padding:12px}}
.imgs{display:flex;flex-direction:column;gap:10px}
.im{background:#fff;border-radius:14px;min-height:300px;display:flex;align-items:center;justify-content:center;overflow:hidden;color:#555}
.im img{max-width:100%;max-height:62vh;object-fit:contain}
.im.prop{border:3px dashed var(--acc)}.cap{font-size:13px;color:var(--mut)}
.t1{font-size:30px;font-weight:750;line-height:1.2;word-break:break-word}.t2{color:var(--acc);font-size:17px}
.row{margin:8px 0;color:var(--mut)}.row b{color:var(--ink);font-weight:600}
.flag{padding:6px 10px;border-radius:8px;font-size:13.5px;border:1px solid var(--warn);color:var(--warn);background:#e0a84a12;margin:5px 0}.flag.bad{color:var(--bad);border-color:var(--bad);background:#ef6b6014}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0;align-items:center}
.big{padding:12px 20px;border-radius:12px;border:0;font-weight:700;font-size:16px;cursor:pointer;color:#111}
.ok{background:var(--ok)}.fix{background:var(--warn)}.bad{background:var(--bad)}.skip{background:transparent;border:1px solid var(--line);color:var(--mut)}
.kbd{font-size:12px;opacity:.7;margin-left:6px;border:1px solid #0004;border-radius:5px;padding:0 5px}
#note{flex:1;min-width:200px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
#empty{display:none;text-align:center;padding:80px;color:var(--mut);font-size:18px}
#done{display:none;padding:18px 24px;max-width:1000px;margin:0 auto}
.dr{display:grid;grid-template-columns:64px 1fr auto;gap:12px;align-items:center;padding:8px;border-bottom:1px solid var(--line)}.dr img{width:64px;height:64px;object-fit:cover;border-radius:8px;background:#fff}
.badge{padding:1px 8px;border-radius:6px;font-size:12px;margin-right:6px;background:#fff2}
</style></head><body>
<header><b>PICTURE MASTER CHECK</b><button class="tab on" id="tq">Queue <span id="cq"></span></button><button class="tab" id="td">Decided <span id="cd"></span></button><span class="sp"></span>
<select id="sf" class="btn"><option value="attn">ต้องตรวจ (high+mid)</option><option value="all">ทั้งหมด</option><option value="high">เฉพาะ high</option></select>
<div class="prog"><i id="pb"></i></div><span class="pill" id="pt"></span><button class="btn" id="undo">ย้อนกลับ (Z)</button><button class="btn" id="ex">Export</button><button class="btn" id="im">Import</button><input type="file" id="imf" accept=".json" hidden></header>
<main id="q"><div class="imgs" id="imgs"></div><div id="info"></div></main><div id="empty">ไม่มีเหลือในคิวนี้แล้ว &#127881;</div>
<main id="done"><input id="dq" class="btn" placeholder="ค้นหา" style="min-width:240px"><div id="dl"></div></main>
<script>
const DATA=__DATA__;const KEY='master_pictures_one:verdicts';
const TAGS=[['find-new','หารูปใหม่'],['clearer','มีรูปที่ชัดเจนกว่านี้'],['outdated','รูปนี้เก่าไป']];
const $=id=>document.getElementById(id);const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let V={};try{V=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const byId={};DATA.forEach(d=>byId[d.id]=d);let queue=[],cur=null,hist=[];
function save(){try{localStorage.setItem(KEY,JSON.stringify(V))}catch(e){}}
function build(){const f=$('sf').value;queue=DATA.filter(d=>!V[d.id]&&(f==='all'||(f==='attn'?(d.sev==='high'||d.sev==='mid'):d.sev===f))).map(d=>d.id);if(!queue.includes(cur))cur=queue[0]||null;render()}
function render(){const n=Object.keys(V).length;$('cq').textContent='('+queue.length+')';$('cd').textContent='('+n+')';$('pt').textContent='คัดแล้ว '+n+' · เหลือ '+queue.length;$('pb').style.width=(n+queue.length?100*n/(n+queue.length):0)+'%';
 const has=!!cur;$('q').style.display=has?'grid':'none';$('empty').style.display=has?'none':'block';if(!has)return;
 const d=byId[cur];
 $('imgs').innerHTML='<div class="cap">รูปปัจจุบันในเกม</div><div class="im"><img referrerpolicy="no-referrer" src="'+esc(d.img)+'" onerror="this.parentNode.textContent=\'รูปโหลดไม่ขึ้น (อาจเสีย)\'"></div>'+
  (d.prop?'<div class="cap" style="color:var(--acc)">รูปที่เสนอใหม่: '+esc(d.prop.label)+' · '+esc(d.prop.file)+'</div><div class="im prop"><img referrerpolicy="no-referrer" src="'+esc(d.prop.url)+'"></div>':'');
 $('info').innerHTML='<div class="t1">'+esc(d.name)+'</div><div class="t2">'+esc(d.cat)+' · '+(d.play?'เล่นได้ใน master':'ปิดไว้ใน master')+'</div>'+
  '<div class="row"><b>คำตอบที่รับ:</b> '+esc(d.alias)+'</div><div class="row"><b>คำใบ้:</b> '+esc(d.hint)+'</div>'+
  d.issues.map(i=>'<div class="flag '+(d.sev==='high'?'bad':'')+'">'+esc(i)+'</div>').join('')+
  '<div class="row" style="font-size:12px">'+esc(d.file)+'</div>'+
  '<div class="acts"><button class="big ok" id="bKeep">รูปเดิมใช้ได้<span class="kbd">&rarr;</span></button>'+(d.prop?'<button class="big ok" id="bProp" style="background:var(--acc)">ใช้รูปที่เสนอใหม่<span class="kbd">P</span></button>':'')+'</div>'+
  '<div class="pill">มีปัญหา (เก็บไว้ในเกมก่อน แล้วให้ Claude หา/แก้ภายหลัง):</div><div class="acts">'+TAGS.map((t,i)=>'<button class="big fix tg" data-t="'+t[0]+'">'+t[1]+'<span class="kbd">'+(i+1)+'</span></button>').join('')+'</div>'+
  '<div class="pill">รูปผิดคำตอบ / ไม่ควรอยู่ในเกม:</div><div class="acts"><button class="big bad" id="bBad">เอาออกจากเกม<span class="kbd">&larr;</span></button><button class="big skip" id="bSkip">ข้าม<span class="kbd">S</span></button><input id="note" placeholder="โน้ต (กด N)"></div>';
 $('bKeep').onclick=()=>dec('keep');if($('bProp'))$('bProp').onclick=()=>dec('ok');$('bBad').onclick=()=>dec('bad');$('bSkip').onclick=skip;
 document.querySelectorAll('.tg').forEach(b=>b.onclick=()=>dec('fix',[b.dataset.t]))}
function dec(v,tags){if(!cur)return;V[cur]={v:v,g:tags||[],n:$('note')?$('note').value:'',t:Date.now()};hist.push(cur);save();const i=queue.indexOf(cur);queue=queue.filter(x=>x!==cur);cur=queue[Math.min(i,queue.length-1)]||null;render()}
function skip(){if(!cur)return;queue=queue.filter(x=>x!==cur);queue.push(cur);cur=queue[0];render()}
function undo(){const id=hist.pop();if(!id)return;delete V[id];save();queue.unshift(id);cur=id;render()}
$('undo').onclick=undo;$('sf').onchange=build;
$('tq').onclick=()=>{$('done').style.display='none';$('tq').classList.add('on');$('td').classList.remove('on');build()};
$('td').onclick=()=>{$('q').style.display='none';$('empty').style.display='none';$('done').style.display='block';$('td').classList.add('on');$('tq').classList.remove('on');rd()};
const LBL={keep:'เดิมใช้ได้',ok:'ใช้รูปเสนอ',fix:'ต้องแก้',bad:'เอาออก'};
function rd(){const q=$('dq').value.toLowerCase();const ids=Object.keys(V).filter(id=>byId[id]&&(!q||byId[id].name.toLowerCase().includes(q))).sort((a,b)=>V[b].t-V[a].t);
 $('dl').innerHTML=ids.slice(0,300).map(id=>{const d=byId[id],o=V[id];return '<div class="dr"><img src="'+esc(d.img)+'"><div><span class="badge">'+LBL[o.v]+'</span>'+esc(d.name)+'<div class="pill">'+esc((o.g||[]).join(', '))+(o.n?' · '+esc(o.n):'')+'</div></div><button class="mini" data-b="'+id+'">กลับไปคิว</button></div>'}).join('');
 document.querySelectorAll('[data-b]').forEach(b=>b.onclick=()=>{delete V[b.dataset.b];save();rd();render()})}
$('dq').oninput=rd;
$('ex').onclick=()=>{const rows=Object.entries(V).map(([k,o])=>({id:k,verdict:o.v,tags:o.g||[],note:o.n||''}));const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(rows,null,1)],{type:'application/json'}));a.download='master_pictures_review.json';a.click()};
$('im').onclick=()=>$('imf').click();$('imf').onchange=e=>{e.target.files[0].text().then(t=>{JSON.parse(t).forEach(r=>{if(r.id&&r.verdict)V[r.id]={v:r.verdict,g:r.tags||[],n:r.note||'',t:Date.now()}});save();build();alert('นำเข้าแล้ว')})};
document.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)){if(e.key==='Escape'||e.key==='Enter')document.activeElement.blur();return}
 if($('q').style.display==='none')return;const k=e.key;
 if(k==='ArrowRight'||k==='Enter')dec('keep');else if(k==='ArrowLeft'||k==='Backspace')dec('bad');else if(k>='1'&&k<='3')dec('fix',[TAGS[+k-1][0]]);
 else if((k==='p'||k==='P')&&byId[cur]&&byId[cur].prop)dec('ok');else if(k==='s'||k==='S')skip();else if(k==='z'||k==='Z')undo();else if(k==='n'||k==='N'){e.preventDefault();$('note').focus()}});
build();
</script></body></html>"""
out = os.path.join(ROOT, "data", "expansion", "review", "master_pictures_one.html")
open(out, "w", encoding="utf-8").write(HTML.replace("__DATA__", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")))
print("wrote", out, len(rows), {s: sum(1 for r in rows if r["sev"] == s) for s in SEV})
