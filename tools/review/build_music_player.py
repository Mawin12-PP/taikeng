#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turntable-style music review page: data/expansion/review/music_player.html

  python tools/review/build_music_player.py            # all 3,583 songs
  python tools/review/build_music_player.py --limit 40  # small sample for testing

One song at a time on a spinning record, preview plays automatically, tags + lyrics shown big.
Decided songs leave the queue; the 'Decided' tab lists them and lets you change any decision.
Export -> {id, verdict: ok|bad, note}  ->  python tools/review/apply_review.py music <file>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "data", "expansion")

TEMPLATE = r"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Music turntable review</title>
<style>
:root{--bg:#14110f;--panel:#1d1915;--line:#332c25;--ink:#f1e9df;--mut:#a89c8c;--acc:#e9a23b;--ok:#4cc27d;--bad:#ef6b60;--warn:#e0a84a}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;background:radial-gradient(1200px 700px at 20% 0%,#2a2119 0%,var(--bg) 60%);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",Tahoma,sans-serif}
button,input{font:inherit;color:inherit}
header{display:flex;gap:10px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);background:#0006;position:sticky;top:0;z-index:5;flex-wrap:wrap}
header h1{font-size:16px;margin:0 8px 0 0;letter-spacing:.04em}
.tab{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:transparent;cursor:pointer;color:var(--mut)}
.tab.on{background:var(--acc);color:#1a1209;border-color:var(--acc);font-weight:650}
.sp{flex:1}.pill{font-size:13px;color:var(--mut)}
.prog{width:160px;height:6px;border-radius:9px;background:var(--line);overflow:hidden}.prog>i{display:block;height:100%;background:var(--ok)}
select,.btn{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 10px;cursor:pointer}
.btn:hover{border-color:var(--acc)}
#view-queue{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:28px;padding:22px 24px;max-width:1250px;margin:0 auto}
@media(max-width:820px){#view-queue{grid-template-columns:1fr;padding:14px}}
.deck{display:flex;flex-direction:column;align-items:center;gap:14px}
.platter{position:relative;width:min(100%,380px);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,#222 0 18%,#0c0c0c 19% 100%);box-shadow:0 18px 50px #000a,inset 0 0 0 6px #151515}
.platter::before{content:"";position:absolute;inset:3%;border-radius:50%;background:repeating-radial-gradient(circle,#0000 0 3px,#ffffff0d 3px 4px)}
.platter::after{content:"";position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 20deg,#fff0 0 20%,#ffffff14 25%,#fff0 30% 70%,#ffffff14 75%,#fff0 80%)}
.disc{position:absolute;inset:0;border-radius:50%;animation:spin 3.2s linear infinite;animation-play-state:paused}
.playing .disc{animation-play-state:running}
@keyframes spin{to{transform:rotate(360deg)}}
.label{position:absolute;inset:32%;border-radius:50%;background:#333 center/cover no-repeat;box-shadow:0 0 0 4px #0008}
.hole{position:absolute;inset:48.5%;border-radius:50%;background:var(--bg);box-shadow:0 0 0 2px #0006}
.deck{padding-top:22px}
.arm{position:absolute;right:-2%;top:3%;width:46%;height:8px;background:linear-gradient(90deg,#aaa,#666);border-radius:8px;transform-origin:92% 50%;transform:rotate(18deg);transition:transform .7s;box-shadow:0 3px 8px #0008}
.playing .arm{transform:rotate(42deg)}
.arm::after{content:"";position:absolute;left:-6px;top:-5px;width:18px;height:18px;border-radius:4px;background:#bbb}
.ctl{display:flex;align-items:center;gap:10px;width:min(100%,380px)}
.play{width:46px;height:46px;border-radius:50%;border:0;background:var(--acc);color:#1a1209;font-size:18px;cursor:pointer;flex:none}
.bar{flex:1;height:8px;background:var(--line);border-radius:9px;overflow:hidden;cursor:pointer}.bar>i{display:block;height:100%;width:0;background:var(--acc)}
.vol{width:70px;accent-color:var(--acc)}
.info{min-width:0}
.t1{font-size:30px;font-weight:750;line-height:1.2;word-break:break-word}
.t2{font-size:21px;color:var(--acc);margin-top:2px;word-break:break-word}
.meta{color:var(--mut);margin:6px 0 10px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.chip{padding:3px 10px;border-radius:99px;border:1px solid var(--line);background:#ffffff08;font-size:13px}
.chip.g{border-color:#e9a23b88}.chip.l{border-color:#6aa8ff88}.chip.y{border-color:#9aa}
.flags{display:flex;flex-direction:column;gap:5px;margin:10px 0}
.flag{padding:6px 10px;border-radius:8px;font-size:13.5px;border:1px solid}
.flag.bad{color:var(--bad);border-color:var(--bad);background:#ef6b6014}.flag.warn{color:var(--warn);border-color:var(--warn);background:#e0a84a12}.flag.good{color:var(--ok);border-color:var(--ok);background:#4cc27d12}
.cmp{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;font-size:14px;background:#ffffff08;border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin:8px 0}
.cmp b{color:var(--mut);font-weight:500}.cmp .diff{color:var(--warn);font-weight:650}
.lyr{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:10px}
.lv{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 14px;white-space:pre-line;font-size:16px;line-height:1.65}
.lv h4{margin:0 0 4px;font-size:12px;letter-spacing:.12em;color:var(--mut);text-transform:uppercase}
.actions{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap;align-items:center}
.big{padding:14px 26px;border-radius:12px;border:0;font-weight:750;font-size:17px;cursor:pointer}
.big.ok{background:var(--ok);color:#06210f}.big.bad{background:var(--bad);color:#2b0805}.big.skip{background:transparent;border:1px solid var(--line);color:var(--mut)}
.kbd{font-size:12px;opacity:.7;margin-left:6px;border:1px solid #0004;border-radius:5px;padding:0 5px}
#note{flex:1;min-width:200px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.hint{color:var(--mut);font-size:12.5px;margin-top:10px}
#view-done{display:none;padding:18px 24px;max-width:1100px;margin:0 auto}
.row{display:grid;grid-template-columns:56px 1fr auto;gap:12px;align-items:center;padding:8px;border-bottom:1px solid var(--line)}
.row img{width:56px;height:56px;border-radius:8px;object-fit:cover;background:#333}
.row .tt{font-weight:650}.row .ss{color:var(--mut);font-size:13px}
.badge{display:inline-block;padding:1px 8px;border-radius:6px;font-size:12px;margin-right:6px}.badge.ok{background:#4cc27d22;color:var(--ok)}.badge.bad{background:#ef6b6022;color:var(--bad)}
.row .acts{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.mini{padding:4px 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);cursor:pointer;font-size:13px}
.mini.ok:hover{border-color:var(--ok)}.mini.bad:hover{border-color:var(--bad)}
#empty{display:none;text-align:center;padding:80px 20px;color:var(--mut);font-size:18px;grid-column:1/-1}
#start{position:fixed;inset:0;background:#000d;display:flex;align-items:center;justify-content:center;z-index:20}
#start .box{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:28px 34px;max-width:520px;text-align:center}
#start h2{margin:0 0 8px}#start p{color:var(--mut)}
</style></head><body>
<div id="start"><div class="box"><h2>Music turntable review</h2>
<p>ทีละเพลง เล่นเสียงอัตโนมัติ ดูชื่อเพลง ศิลปิน และเนื้อเพลงว่าตรงกับเสียงไหม<br>เลือกแล้วเพลงนั้นจะหายจากคิว แก้ย้อนหลังได้ที่แท็บ Decided</p>
<p><span class="kbd">→</span> / <span class="kbd">Enter</span> ถูกเพลง &nbsp; <span class="kbd">←</span> / <span class="kbd">Backspace</span> ผิด &nbsp; <span class="kbd">S</span> ข้าม &nbsp; <span class="kbd">Space</span> เล่น/หยุด &nbsp; <span class="kbd">Z</span> ย้อนกลับ &nbsp; <span class="kbd">N</span> พิมพ์โน้ต</p>
<button class="big ok" id="startBtn">เริ่มตรวจ</button></div></div>
<header><h1>MUSIC TURNTABLE</h1>
<button class="tab on" id="tabQ">Queue <span id="cQ"></span></button><button class="tab" id="tabD">Decided <span id="cD"></span></button>
<span class="sp"></span>
<label class="pill">queue <select id="qf"><option value="attn">ต้องตรวจ (auto-reject + review)</option><option value="reject">เฉพาะ auto-reject</option><option value="review">เฉพาะ needs review</option><option value="pass">เฉพาะ auto-pass</option><option value="all">ทั้งหมด</option></select></label>
<div class="prog"><i id="progBar"></i></div><span class="pill" id="progTxt"></span>
<button class="btn" id="undoBtn" title="Z">ย้อนกลับ</button><button class="btn" id="exportBtn">Export</button><button class="btn" id="importBtn">Import</button><input type="file" id="importFile" accept=".json" hidden>
</header>
<main id="view-queue">
<section class="deck"><div class="platter" id="platter"><div class="disc"><div class="label" id="label"></div></div><div class="hole"></div><div class="arm"></div></div>
<div class="ctl"><button class="play" id="playBtn">&#9654;</button><div class="bar" id="seek"><i id="seekFill"></i></div><span class="pill" id="tm">0:00</span><input class="vol" id="vol" type="range" min="0" max="1" step="0.05" value="0.8"></div>
<div class="pill" id="posTxt"></div><div class="pill" id="audStatus" style="min-height:20px"></div></section>
<section class="info" id="info"></section>
<div id="empty">ไม่มีเพลงเหลือในคิวนี้แล้ว &#127881;<br><span style="font-size:14px">เปลี่ยนตัวกรอง queue ด้านบน หรือดูที่แท็บ Decided</span></div>
</main>
<main id="view-done"><div class="bar2" style="display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap"><input id="dq" class="btn" placeholder="ค้นหาเพลง / ศิลปิน" style="min-width:240px"><select id="df"><option value="">ทั้งหมด</option><option value="ok">ถูกเพลง</option><option value="bad">ผิด</option></select><audio id="dAudio" controls style="height:34px"></audio></div><div id="doneList"></div></main>
<audio id="aud" loop preload="auto"></audio>
<script>
const DATA=__DATA__;
const KEY='music_player:verdicts';
const TAGS=[['wrong-audio','เสียงผิดเพลง'],['cover','เป็น cover / คนอื่นร้อง'],['wrong-artist','ศิลปินผิด'],['wrong-lyrics','เนื้อไม่ตรง'],['other-version','เวอร์ชัน live/remix/อื่น']];
let V={};try{V=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
DATA.forEach(d=>{if(d.pre&&!V[d.id])V[d.id]={v:d.pre.v,n:d.pre.n,t:0}});
const byId={};DATA.forEach(d=>byId[d.id]=d);
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
var queue=[],cur=null,hist=[],started=false,pre=null;
const aud=$('aud');let v0='0.8';try{v0=localStorage.getItem('music_player:vol')||'0.8'}catch(e){}
aud.volume=parseFloat(v0);$('vol').value=aud.volume;
function save(){try{localStorage.setItem(KEY,JSON.stringify(V))}catch(e){}}
function decided(id){return V[id]&&V[id].v}
function buildQueue(){const f=$('qf').value;
 queue=DATA.filter(d=>!decided(d.id)&&(f==='all'||(f==='attn'?d.st!=='pass':d.st===f))).map(d=>d.id);
 if(!queue.includes(cur)){cur=queue[0]||null}
 render()}
function stats(){const vals=Object.values(V).filter(o=>o.v);const ok=vals.filter(o=>o.v==='ok').length,bad=vals.filter(o=>o.v==='bad').length;
 $('cQ').textContent='('+queue.length+')';$('cD').textContent='('+(ok+bad)+')';
 $('progTxt').textContent='ถูก '+ok+' · ผิด '+bad+' · เหลือ '+queue.length;
 const tot=ok+bad+queue.length;$('progBar').style.width=(tot?100*(ok+bad)/tot:0)+'%'}
function chip(t,c){return t?'<span class="chip '+(c||'')+'">'+esc(t)+'</span>':''}
function mmss(s){s=Math.floor(s||0);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function render(){stats();
 const has=!!cur;$('empty').style.display=has?'none':'block';$('info').style.display=has?'block':'none';document.querySelector('.deck').style.display=has?'flex':'none';
 if(!has){aud.pause();return}
 const d=byId[cur];
 $('label').style.backgroundImage='url("'+d.cover+'")';
 const diffArtist=d.ia&&d.ia!==d.artist;
 const flags=d.bad.map(x=>'<div class="flag bad">&#10007; '+esc(x)+'</div>').join('')+d.warn.map(x=>'<div class="flag warn">&#9888; '+esc(x)+'</div>').join('')+(d.st==='pass'?'<div class="flag good">&#10003; ผ่านตรวจอัตโนมัติ: เสียง-ชื่อ-ศิลปิน-เนื้อ ยืนยันจากความยาวเพลงตรงกัน</div>':'');
 $('info').innerHTML=
 '<div class="t1">'+esc(d.title)+'</div><div class="t2">'+esc(d.artist)+'</div>'+
 '<div class="meta">'+esc(d.album)+' &middot; '+(d.year||'')+' &middot; '+mmss(d.len)+' &middot; '+esc(d.id)+'</div>'+
 '<div class="chips">'+chip(d.genre,'g')+chip(d.lang,'l')+chip(d.era,'y')+chip(d.fame,'y')+chip(d.atype,'y')+chip(d.vocal,'y')+'</div>'+
 '<div class="cmp"><b>ชื่อเพลง (record)</b><span>'+esc(d.title)+'</span><b>ชื่อเพลง (iTunes)</b><span class="'+(d.it&&d.it!==d.rt?'diff':'')+'">'+esc(d.it)+'</span>'+
 '<b>ศิลปิน (record)</b><span>'+esc(d.artist)+'</span><b>ศิลปิน (iTunes)</b><span class="'+(diffArtist?'diff':'')+'">'+esc(d.ia)+'</span><b>อัลบั้ม</b><span>'+esc(d.album)+'</span></div>'+
 '<div class="flags">'+flags+'</div>'+
 '<div class="lyr"><div class="lv"><h4>Easy &middot; chorus</h4>'+esc(d.easy)+'</div><div class="lv"><h4>Medium</h4>'+esc(d.med)+'</div><div class="lv"><h4>Hard</h4>'+esc(d.hard)+'</div></div>'+
 '<div class="actions"><span class="pill">ถ้าผิด เลือกสาเหตุ (กดแล้วเอาออก+ไปเพลงถัดไป):</span>'+TAGS.map((t,i)=>'<button class="big bad tg" data-t="'+t[0]+'">'+t[1]+'<span class="kbd">'+(i+1)+'</span></button>').join('')+'</div>'+
 '<div class="actions"><button class="big bad" id="bBad">ผิดอื่นๆ (พิมพ์โน้ต)<span class="kbd">&larr;</span></button><button class="big ok" id="bOk">ถูกเพลง<span class="kbd">&rarr;</span></button><button class="big skip" id="bSkip">ข้าม<span class="kbd">S</span></button><input id="note" placeholder="โน้ต (กด N)"></div>'+
 '<div class="hint">ฟังเสียงแล้วดูว่าเนื้อ 3 ระดับตรงกับเพลงที่ร้องจริงไหม ศิลปินตรงไหม ไม่ใช่ cover / remix / live ที่คนละเวอร์ชัน</div>';
 document.querySelectorAll('.tg').forEach(b=>b.onclick=()=>decide('bad',[b.dataset.t]));$('bOk').onclick=()=>decide('ok');$('bBad').onclick=()=>decide('bad');$('bSkip').onclick=skip;
 $('posTxt').textContent='เพลงที่ '+(queue.indexOf(cur)+1)+' จาก '+queue.length+' ในคิว';
 playCur()}
function setAudStatus(t,bad){const e=$('audStatus');if(e){e.textContent=t;e.style.color=bad?'var(--bad)':'var(--mut)'}}
function tryPlay(){if(!started||!cur)return;const p=aud.play();if(p&&p.catch)p.catch(err=>{setAudStatus(err&&err.name==='NotAllowedError'?'เบราว์เซอร์บล็อกเสียงอัตโนมัติ: กดปุ่มเล่น (หรือ Space) หนึ่งครั้ง':'เล่นเสียงไม่ได้: '+(err&&err.message||err),true)})}
function playCur(){const d=byId[cur];if(!d)return;
 retry=0;aud.pause();aud.src=d.audio;aud.dataset.id=d.id;aud.load();setAudStatus('กำลังโหลดเสียง...');
 tryPlay()}
aud.addEventListener('playing',()=>{retry=0;preloadNext()});
aud.addEventListener('canplay',()=>{setAudStatus('');if(started&&aud.paused&&!userPaused)tryPlay()});
var retry=0;
aud.addEventListener('error',()=>{const c=aud.error&&aud.error.code;const d=byId[cur];
 if(d&&retry<3){retry++;setAudStatus('โหลดเสียงไม่ขึ้น ลองใหม่ครั้งที่ '+retry+'...');
  setTimeout(()=>{if(cur!==d.id)return;aud.src=d.audio+(d.audio.indexOf('?')<0?'?':'&')+'r='+Date.now();aud.load();tryPlay()},800*retry);return}
 setAudStatus('โหลดเสียงไม่ขึ้นหลังลอง 3 ครั้ง (รหัส '+c+') — น่าจะเป็นที่เครือข่าย/iTunes ไม่ใช่เพลงผิด: กด S ข้ามไปก่อน อย่าติดป้ายผิด',true)});
aud.addEventListener('stalled',()=>setAudStatus('เสียงโหลดช้า...'));
var userPaused=false;
function preloadNext(){const i=queue.indexOf(cur);const n=byId[queue[i+1]];if(!n)return;pre=new Audio();pre.preload='auto';pre.src=n.audio}
function next(){const i=queue.indexOf(cur);queue=queue.filter(x=>x!==cur);cur=queue[Math.min(i,queue.length-1)]||null;render()}
function decide(v,tags){if(!cur)return;const n=$('note')?$('note').value:'';V[cur]={v:v,n:n,g:tags||[],t:Date.now()};hist.push(cur);save();next()}
function skip(){if(!cur)return;queue=queue.filter(x=>x!==cur);queue.push(cur);cur=queue[0];render()}
function undo(){const id=hist.pop();if(!id)return;delete V[id];save();
 const f=$('qf').value;if(!queue.includes(id))queue.unshift(id);cur=id;render()}
aud.addEventListener('play',()=>{$('platter').classList.add('playing');$('playBtn').innerHTML='&#10074;&#10074;'});
aud.addEventListener('pause',()=>{$('platter').classList.remove('playing');$('playBtn').innerHTML='&#9654;'});
aud.addEventListener('timeupdate',()=>{$('seekFill').style.width=(aud.duration?100*aud.currentTime/aud.duration:0)+'%';$('tm').textContent=mmss(aud.currentTime)});
$('playBtn').onclick=()=>{if(aud.paused){userPaused=false;tryPlay()}else{userPaused=true;aud.pause()}};
$('seek').onclick=e=>{const r=e.currentTarget.getBoundingClientRect();if(aud.duration)aud.currentTime=aud.duration*(e.clientX-r.left)/r.width};
$('vol').oninput=e=>{aud.volume=+e.target.value;try{localStorage.setItem('music_player:vol',e.target.value)}catch(_){}};
$('startBtn').onclick=()=>{started=true;$('start').style.display='none';buildQueue()};
$('qf').onchange=buildQueue;$('undoBtn').onclick=undo;
$('tabQ').onclick=()=>tab('q');$('tabD').onclick=()=>tab('d');
function tab(t){$('view-queue').style.display=t==='q'?'grid':'none';$('view-done').style.display=t==='d'?'block':'none';
 $('tabQ').classList.toggle('on',t==='q');$('tabD').classList.toggle('on',t==='d');
 if(t==='d'){aud.pause();renderDone()}else{buildQueue()}}
function renderDone(){const q=$('dq').value.toLowerCase(),f=$('df').value;
 const ids=Object.keys(V).filter(id=>V[id].v&&byId[id]).sort((a,b)=>(V[b].t||0)-(V[a].t||0));
 const rows=ids.filter(id=>(!f||V[id].v===f)&&(!q||(byId[id].title+' '+byId[id].artist).toLowerCase().includes(q)));
 $('doneList').innerHTML=rows.slice(0,300).map(id=>{const d=byId[id],o=V[id];
  return '<div class="row"><img loading="lazy" src="'+esc(d.cover)+'"><div><div class="tt"><span class="badge '+o.v+'">'+(o.v==='ok'?'ถูกเพลง':'ผิด')+'</span>'+esc(d.title)+'</div><div class="ss">'+esc(d.artist)+' &middot; '+esc(d.album)+' &middot; '+esc(d.genre)+((o.g&&o.g.length)?' &middot; สาเหตุ: '+esc(o.g.join(', ')):'')+(o.n?' &middot; โน้ต: '+esc(o.n):'')+'</div></div>'+
  '<div class="acts"><button class="mini" data-p="'+id+'">&#9654; ฟัง</button><button class="mini ok" data-s="'+id+'|ok">ถูก</button><button class="mini bad" data-s="'+id+'|bad">ผิด</button><button class="mini" data-b="'+id+'">กลับไปคิว</button><button class="mini" data-n="'+id+'">โน้ต</button></div></div>'}).join('')+(rows.length>300?'<div class="pill" style="padding:10px">แสดง 300 จาก '+rows.length+' (ใช้ค้นหา)</div>':'')+(rows.length?'':'<div class="pill" style="padding:30px;text-align:center">ยังไม่มีเพลงที่ตัดสินแล้ว</div>');
 document.querySelectorAll('#doneList [data-p]').forEach(b=>b.onclick=()=>{const d=byId[b.dataset.p];$('dAudio').src=d.audio;$('dAudio').play().catch(()=>{})});
 document.querySelectorAll('#doneList [data-s]').forEach(b=>b.onclick=()=>{const [id,v]=b.dataset.s.split('|');V[id].v=v;V[id].t=Date.now();save();renderDone();stats()});
 document.querySelectorAll('#doneList [data-b]').forEach(b=>b.onclick=()=>{delete V[b.dataset.b];save();renderDone();stats()});
 document.querySelectorAll('#doneList [data-n]').forEach(b=>b.onclick=()=>{const id=b.dataset.n;const t=prompt('โน้ต',V[id].n||'');if(t!==null){V[id].n=t;save();renderDone()}})}
$('dq').oninput=renderDone;$('df').onchange=renderDone;
$('exportBtn').onclick=()=>{const rows=Object.entries(V).filter(([k,o])=>o.v).map(([k,o])=>({id:k,verdict:o.v,note:o.n||'',tags:o.g||[]}));
 const b=new Blob([JSON.stringify(rows,null,1)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='music_review.json';a.click()};
$('importBtn').onclick=()=>$('importFile').click();
$('importFile').onchange=e=>{const f=e.target.files[0];if(!f)return;f.text().then(t=>{try{JSON.parse(t).forEach(r=>{if(r.id&&(r.verdict==='ok'||r.verdict==='bad'))V[r.id]={v:r.verdict,n:r.note||'',g:r.tags||[],t:Date.now()}});save();buildQueue();alert('นำเข้าแล้ว')}catch(err){alert('ไฟล์ไม่ถูกต้อง')}})};
document.addEventListener('keydown',e=>{const typing=/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName);
 if(typing){if(e.key==='Escape'||e.key==='Enter'&&document.activeElement.id==='note'){document.activeElement.blur()}return}
 if($('view-queue').style.display==='none')return;
 const k=e.key;
 if(k==='ArrowRight'||k==='Enter'){e.preventDefault();decide('ok')}
 else if(k==='ArrowLeft'||k==='Backspace'){e.preventDefault();decide('bad')}
 else if(k>='1'&&k<='5'){e.preventDefault();decide('bad',[TAGS[+k-1][0]])}
 else if(k==='s'||k==='S'||k==='ArrowDown'){e.preventDefault();skip()}
 else if(k===' '){e.preventDefault();$('playBtn').click()}
 else if(k==='z'||k==='Z'){undo()}
 else if(k==='n'||k==='N'){e.preventDefault();$('note')&&$('note').focus()}});
buildQueue();
</script></body></html>"""


def master_data():
    M = json.load(open(os.path.join(ROOT, "data", "Music_MasterData.json"), encoding="utf-8"))
    A = json.load(open(os.path.join(EXP, "audit", "music_master_audit.json"), encoding="utf-8"))
    st = {"high": "reject", "mid": "review", "low": "pass", "ok": "pass"}
    data = []
    for r in M:
        a = A[r["track_id"]]
        nb = a["n_bad"]
        data.append({
            "id": r["track_id"], "st": st[a["sev"]], "bad": a["issues"][:nb], "warn": a["issues"][nb:],
            "title": r["title"], "rt": r.get("raw_title", r["title"]), "it": a.get("itunes_title") or "",
            "artist": r["artist"], "ia": a.get("itunes_artist") or "", "album": a.get("album") or "", "len": 0,
            "year": r.get("release_year"), "genre": r.get("genre"), "lang": r.get("language"), "era": r.get("era_tag"),
            "fame": r.get("fame_tier"), "atype": r.get("artist_type"), "vocal": r.get("vocal_gender"),
            "audio": r["audio_preview_url"], "cover": r["cover_image_url"], "pre": None,
            "easy": r.get("lyrics_hook") or "", "med": "(master เก็บแค่ท่อนฮุก ยังไม่มีท่อน medium/hard)" + chr(10) * 2 + (r.get("translated_lyrics") or ""), "hard": ""})
    order = {"reject": 0, "review": 1, "pass": 2}
    data.sort(key=lambda d: (order[d["st"]], d["artist"], d["title"]))
    return data


def main():
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    if "--master" in sys.argv:
        data = master_data()
        blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        html = TEMPLATE.replace("__DATA__", blob).replace("music_player:verdicts", "music_master:verdicts").replace("MUSIC TURNTABLE", "MUSIC MASTER CHECK")
        out = os.path.join(EXP, "review", "music_master_player.html")
        open(out, "w", encoding="utf-8").write(html)
        print("wrote", out, len(data), "songs")
        return
    rep = json.load(open(os.path.join(EXP, "music_verify_report.json"), encoding="utf-8"))
    cands = {r["track_id"]: r for r in json.load(open(os.path.join(EXP, "music_candidates.json"), encoding="utf-8"))}
    off = {}
    op = os.path.join(ROOT, "tools", "expansion", "cache", "verify_offline.json")
    if os.path.exists(op):
        off = json.load(open(op, encoding="utf-8"))
    data = []
    ap = {}
    app = os.path.join(EXP, "music_approved.json")
    if os.path.exists(app):
        ap = {a["id"]: a for a in json.load(open(app, encoding="utf-8"))}
    for tid, v in rep.items():
        r = cands.get(tid)
        if not r:
            continue
        if tid in ap and not ap[tid].get("note"):
            continue  # already approved, no pending comment -> not shown again
        ls = r.get("lyric_sections") or {}
        o = off.get(tid, {})
        data.append({
            "id": tid, "st": v["status"], "bad": v["bad"], "warn": v["warn"],
            "title": r["title"], "rt": r.get("raw_title", r["title"]), "it": o.get("itunes_title") or r.get("raw_title", ""),
            "artist": r["artist"], "ia": v.get("itunes_artist") or "", "album": v.get("album") or "", "len": v.get("length") or 0,
            "year": r.get("release_year"), "genre": r.get("genre"), "lang": r.get("language"), "era": r.get("era_tag"),
            "fame": r.get("fame_tier"), "atype": r.get("artist_type"), "vocal": r.get("vocal_gender"),
            "pre": ({"v": "ok", "n": ap[tid]["note"]} if tid in ap else None),
            "audio": r["audio_preview_url"], "cover": r["cover_image_url"],
            "easy": "\n".join((ls.get("easy") or {}).get("lines", [])), "med": "\n".join((ls.get("medium") or {}).get("lines", [])),
            "hard": "\n".join((ls.get("hard") or {}).get("lines", []))})
    order = {"reject": 0, "review": 1, "pass": 2}
    data.sort(key=lambda d: (order[d["st"]], d["artist"], d["title"]))
    if limit:
        # sample across statuses so every state can be tested
        data = data[:limit // 3] + [d for d in data if d["st"] == "review"][:limit // 3] + [d for d in data if d["st"] == "pass"][:limit // 3]
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = os.path.join(EXP, "review", "music_player_sample.html" if limit else "music_player.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(TEMPLATE.replace("__DATA__", blob))
    print("wrote", out, len(data), "songs")


if __name__ == "__main__":
    main()
