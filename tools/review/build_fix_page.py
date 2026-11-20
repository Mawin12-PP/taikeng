#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One-at-a-time confirm page for replacement images found by find_fix_images.py
  python tools/review/build_fix_page.py [picture|logo|landmark]   (no arg = all kinds in one page)
-> data/expansion/review/fix_images.html
Export -> [{id, kind, verdict: use|keep|remove, url, note}] -> python tools/review/apply_fix_images.py <file>
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXP = os.path.join(ROOT, "data", "expansion")
F = json.load(open(os.path.join(EXP, "audit", "fix_proposals.json"), encoding="utf-8"))
only = sys.argv[1] if len(sys.argv) > 1 else None
rows = []
for kind in ("picture", "logo", "landmark"):
    if only and kind != only:
        continue
    for i, v in F[kind].items():
        rows.append({"id": i, "kind": kind, **v})
rows.sort(key=lambda r: (0 if r["cands"] else 1, r["kind"], r["name"]))

HTML = r"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fix images confirm</title><style>
:root{--bg:#14110f;--panel:#1d1915;--line:#332c25;--ink:#f1e9df;--mut:#a89c8c;--acc:#e9a23b;--ok:#4cc27d;--bad:#ef6b60}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Tahoma,sans-serif}
button,input{font:inherit;color:inherit}
header{display:flex;gap:10px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);flex-wrap:wrap;position:sticky;top:0;background:#14110fee;z-index:5}
.btn{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:var(--panel);cursor:pointer;color:var(--mut)}
.sp{flex:1}.pill{color:var(--mut);font-size:13px}.prog{width:160px;height:6px;background:var(--line);border-radius:9px;overflow:hidden}.prog>i{display:block;height:100%;background:var(--ok)}
main{max-width:1300px;margin:0 auto;padding:18px 24px}
.t1{font-size:26px;font-weight:750}.t2{color:var(--acc)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin:14px 0}
.box{background:var(--panel);border:2px solid var(--line);border-radius:14px;padding:8px;cursor:pointer}
.box.sel{border-color:var(--ok);box-shadow:0 0 0 2px #4cc27d55}.box.old{cursor:default;opacity:.9}
.im{background:#fff;border-radius:10px;height:260px;display:flex;align-items:center;justify-content:center;overflow:hidden;color:#555}.im img{max-width:100%;max-height:100%;object-fit:contain}
.cap{font-size:12.5px;color:var(--mut);margin-top:6px;word-break:break-word}.cap b{color:var(--ink)}
.acts{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.big{padding:12px 20px;border-radius:12px;border:0;font-weight:700;font-size:16px;cursor:pointer;color:#111}
.ok{background:var(--ok)}.bad{background:var(--bad)}.skip{background:transparent;border:1px solid var(--line);color:var(--mut)}.keep{background:#e0a84a}
.kbd{font-size:12px;opacity:.7;margin-left:6px;border:1px solid #0004;border-radius:5px;padding:0 5px}
input.t{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px;min-width:260px;flex:1}
#empty{display:none;text-align:center;padding:80px;color:var(--mut);font-size:18px}
</style></head><body>
<header><b>FIX IMAGES CONFIRM</b><span class="sp"></span><div class="prog"><i id="pb"></i></div><span class="pill" id="pt"></span><button class="btn" id="undo">ย้อนกลับ (Z)</button><button class="btn" id="ex">Export</button></header>
<main id="m"></main><div id="empty">ครบแล้ว &#127881; กด Export</div>
<script>
const DATA=__DATA__;const KEY='fix_images:verdicts';
const $=id=>document.getElementById(id);const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let V={};try{V=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const key=d=>d.kind+':'+d.id;let queue=[],cur=null,sel=0,hist=[];
function save(){try{localStorage.setItem(KEY,JSON.stringify(V))}catch(e){}}
function build(){queue=DATA.filter(d=>!V[key(d)]);if(!queue.includes(cur))cur=queue[0]||null;sel=0;render()}
function render(){const n=Object.keys(V).length;$('pt').textContent='ตัดสินแล้ว '+n+' / '+DATA.length;$('pb').style.width=100*n/DATA.length+'%';
 $('empty').style.display=cur?'none':'block';$('m').style.display=cur?'block':'none';if(!cur)return;
 const d=cur;const kl={picture:'Picture Reveal',logo:'Logo',landmark:'Landmark'}[d.kind];
 $('m').innerHTML='<div class="t1">'+esc(d.name)+'</div><div class="t2">'+kl+' · '+esc(d.id)+(d.note?' · โน้ตของคุณ: '+esc(d.note):'')+'</div>'+
 '<div class="grid"><div class="box old"><div class="im"><img referrerpolicy="no-referrer" src="'+esc(d.old)+'" onerror="this.parentNode.textContent=\'รูปเดิมโหลดไม่ขึ้น\'"></div><div class="cap"><b>รูปเดิม</b></div></div>'+
 d.cands.map((c,i)=>'<div class="box cand'+(i===sel?' sel':'')+'" data-i="'+i+'"><div class="im"><img referrerpolicy="no-referrer" src="'+esc(c.url)+'" onerror="this.parentNode.textContent=\'โหลดไม่ขึ้น\'"></div><div class="cap"><b>ตัวเลือก '+(i+1)+'</b> ['+esc(c.src)+'] '+esc(c.label)+'<br>'+esc(c.file)+'</div></div>').join('')+'</div>'+
 (d.cands.length?'':'<div class="cap" style="color:var(--bad)">หารูปอัตโนมัติไม่เจอ — วางลิงก์รูปเองด้านล่าง หรือข้าม/เก็บรูปเดิม</div>')+
 '<div class="acts"><input class="t" id="url" placeholder="หรือวางลิงก์รูปเอง (https://...)"><input class="t" id="note" placeholder="โน้ต (ไม่บังคับ)"></div>'+
 '<div class="acts">'+(d.cands.length?'<button class="big ok" id="bUse">ใช้รูปที่เลือก (กรอบเขียว)<span class="kbd">Enter</span></button>':'')+'<button class="big ok" id="bUrl" style="background:var(--acc)">ใช้ลิงก์ที่วาง</button><button class="big keep" id="bKeep">เก็บรูปเดิม</button><button class="big bad" id="bDel">เอาออกจากเกม</button><button class="big skip" id="bSkip">ข้าม<span class="kbd">S</span></button></div>'+
 '<div class="pill">กด 1–5 เพื่อเลือกตัวเลือก · Enter ใช้รูปที่เลือก · K เก็บเดิม · S ข้าม · Z ย้อนกลับ</div>';
 document.querySelectorAll('.cand').forEach(b=>b.onclick=()=>{sel=+b.dataset.i;document.querySelectorAll('.cand').forEach(x=>x.classList.toggle('sel',x===b))});
 if($('bUse'))$('bUse').onclick=()=>dec('use',d.cands[sel].url);
 $('bUrl').onclick=()=>{const u=$('url').value.trim();if(!/^https?:\/\//.test(u)){alert('ลิงก์ไม่ถูกต้อง');return}dec('use',u)};
 $('bKeep').onclick=()=>dec('keep','');$('bDel').onclick=()=>dec('remove','');$('bSkip').onclick=skip}
function dec(v,url){if(!cur)return;V[key(cur)]={v:v,u:url,n:$('note')?$('note').value:'',t:Date.now()};hist.push(key(cur));save();const i=queue.indexOf(cur);queue=queue.filter(x=>x!==cur);cur=queue[Math.min(i,queue.length-1)]||null;sel=0;render()}
function skip(){queue=queue.filter(x=>x!==cur);queue.push(cur);cur=queue[0];sel=0;render()}
function undo(){const k=hist.pop();if(!k)return;delete V[k];save();const d=DATA.find(x=>key(x)===k);queue.unshift(d);cur=d;sel=0;render()}
$('undo').onclick=undo;
$('ex').onclick=()=>{const rows=DATA.filter(d=>V[key(d)]).map(d=>({id:d.id,kind:d.kind,verdict:V[key(d)].v,url:V[key(d)].u||'',note:V[key(d)].n||''}));const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(rows,null,1)],{type:'application/json'}));a.download='fix_images_review.json';a.click()};
document.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)){if(e.key==='Escape')document.activeElement.blur();return}
 if(!cur)return;const k=e.key;
 if(k>='1'&&k<='5'&&cur.cands[+k-1]){sel=+k-1;document.querySelectorAll('.cand').forEach((x,i)=>x.classList.toggle('sel',i===sel))}
 else if(k==='Enter'&&cur.cands.length)dec('use',cur.cands[sel].url);else if(k==='k'||k==='K')dec('keep','');else if(k==='s'||k==='S')skip();else if(k==='z'||k==='Z')undo()});
build();
</script></body></html>"""
out = os.path.join(EXP, "review", "fix_images.html")
open(out, "w", encoding="utf-8").write(HTML.replace("__DATA__", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")))
print("wrote", out, len(rows), "with candidates:", sum(1 for r in rows if r["cands"]))
