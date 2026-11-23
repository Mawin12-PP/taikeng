// Builds the ชาเย็น (word-on-your-forehead) data for the web from ../data/Chayen_Decks.csv and ../data/Chayen_Cards.csv
// (format: docs/chayen-plan.md). Writes public/data/chayen-decks.json (deck list with counts, loaded by the deck browser)
// and public/data/chayen-cards.json (all cards, loaded when a round starts).
// While those CSV files do not exist yet, a small sample set is built from data the site already has, so the game can be tried.
import fs from 'node:fs'
import path from 'node:path'

const DATA = path.resolve('../data')
const OUT = path.resolve('public/data')
const LEVELS = ['easy', 'medium', 'hard']
const KINDS = ['word', 'act', 'sound']
// decks with fewer cards are not shown yet (a 60 second round uses 10 to 20 cards; they fill up as later groups are added)
const MIN_CARDS = 30

function parseCsv(text) {
  const rows = []
  let row = [], cell = '', q = false
  text = text.replace(/^﻿/, '')
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (q) {
      if (c === '"' && text[i + 1] === '"') { cell += '"'; i++ }
      else if (c === '"') q = false
      else cell += c
    } else if (c === '"') q = true
    else if (c === ',') { row.push(cell); cell = '' }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++
      row.push(cell); cell = ''
      if (row.some(x => x.trim() !== '')) rows.push(row)
      row = []
    } else cell += c
  }
  row.push(cell)
  if (row.some(x => x.trim() !== '')) rows.push(row)
  const head = rows.shift()?.map(h => h.trim().toLowerCase()) ?? []
  return rows.map(r => Object.fromEntries(head.map((h, i) => [h, (r[i] ?? '').trim()])))
}

const problems = []
let decks, cards, sample = false

const decksCsv = path.join(DATA, 'Chayen_Decks.csv')
const cardsCsv = path.join(DATA, 'Chayen_Cards.csv')
if (fs.existsSync(decksCsv) && fs.existsSync(cardsCsv)) {
  decks = parseCsv(fs.readFileSync(decksCsv, 'utf8')).map(d => ({
    id: d.deck_id, title: d.title, group: d.group, groupTitle: d.group_title,
    kind: KINDS.includes(d.kind) ? d.kind : 'word', target: Number(d.target) || null,
  }))
  const deckIds = new Set(decks.map(d => d.id))
  const seen = new Set()
  cards = []
  for (const c of parseCsv(fs.readFileSync(cardsCsv, 'utf8'))) {
    const d = c.decks.split('|').map(s => s.trim()).filter(Boolean)
    const bad = d.filter(x => !deckIds.has(x))
    if (!c.word) { problems.push(`${c.id}: empty word`); continue }
    if (seen.has(c.id)) problems.push(`${c.id}: duplicate id`)
    seen.add(c.id)
    if (bad.length) problems.push(`${c.id} ${c.word}: unknown deck ${bad.join(', ')}`)
    if (!LEVELS.includes(c.level)) problems.push(`${c.id} ${c.word}: level "${c.level}"`)
    const ok = d.filter(x => deckIds.has(x))
    if (!ok.length) continue
    cards.push({ id: c.id, w: c.word, l: LEVELS.includes(c.level) ? c.level[0] : 'm', d: ok, t: c.tags ? c.tags.split('|').map(s => s.trim()).filter(Boolean) : [] })
  }
} else {
  // sample decks from existing packs, until Antigravity delivers the real files
  sample = true
  const pack = n => JSON.parse(fs.readFileSync(path.join(OUT, n + '.json'), 'utf8'))
  const lvl = (i, n) => (i < n * 0.5 ? 'e' : i < n * 0.85 ? 'm' : 'h')
  decks = [
    { id: 'provinces', title: 'จังหวัดประเทศไทย', group: 'travel', groupTitle: 'ท่องเที่ยว / รอบโลก', kind: 'word' },
    { id: 'countries', title: 'ประเทศ', group: 'travel', groupTitle: 'ท่องเที่ยว / รอบโลก', kind: 'word' },
    { id: 'world-brands', title: 'แบรนด์ดังรอบโลก', group: 'business', groupTitle: 'ธุรกิจ / แบรนด์', kind: 'word' },
    { id: 'thai-artists', title: 'ศิลปินไทยสุดฮิต', group: 'music', groupTitle: 'เพลง', kind: 'word' },
    { id: 'kpop-artists', title: 'ศิลปิน K-Pop', group: 'music', groupTitle: 'เพลง', kind: 'word' },
    { id: 'act-animals', title: 'ทำท่าสัตว์', group: 'act', groupTitle: 'แสดงท่าทาง / เลียนแบบ', kind: 'act' },
  ]
  cards = []
  const add = (deck, words) => words.forEach((w, i) => cards.push({ id: deck + '-' + i, w, l: lvl(i, words.length), d: [deck], t: [] }))
  add('provinces', pack('provinces').map(p => p.th))
  add('countries', pack('countries').filter(c => c.capital).map(c => c.th).slice(0, 120))
  add('world-brands', pack('logos').map(l => l.brand).slice(0, 120))
  const music = pack('music')
  const count = new Map()
  for (const t of music) count.set(t.artist + '|' + t.genre, (count.get(t.artist + '|' + t.genre) ?? 0) + 1)
  const artists = g => [...count].filter(([k]) => g(k.split('|')[1])).sort((a, b) => b[1] - a[1]).map(([k]) => k.split('|')[0])
  add('thai-artists', [...new Set(artists(g => g !== 'k-pop' && g !== 'western'))].slice(0, 100))
  add('kpop-artists', [...new Set(artists(g => g === 'k-pop'))].slice(0, 80))
  add('act-animals', ['ช้าง', 'ลิง', 'แมว', 'หมา', 'ไก่', 'เป็ด', 'งู', 'กบ', 'จระเข้', 'กระต่าย', 'นกแก้ว', 'เพนกวิน', 'ม้า', 'วัว', 'หมู', 'ปลา', 'ปู', 'ผีเสื้อ', 'ยีราฟ', 'จิงโจ้', 'หมี', 'สิงโต', 'เสือ', 'ค้างคาว', 'แมงมุม', 'หอยทาก', 'ปลาหมึก', 'แมวน้ำ', 'นกฮูก', 'กอริลลา'])
}

// deck list with card counts per level
const byDeck = new Map(decks.map(d => [d.id, { e: 0, m: 0, h: 0 }]))
for (const c of cards) for (const d of c.d) byDeck.get(d)[c.l]++
const total = d => d.count.e + d.count.m + d.count.h
const counted = decks.map(d => ({ ...d, count: byDeck.get(d.id) }))
const deckOut = counted.filter(d => total(d) >= MIN_CARDS)
const hidden = counted.filter(d => total(d) < MIN_CARDS)
if (hidden.length) console.log(`[chayen] ${hidden.length} decks hidden (under ${MIN_CARDS} cards): ` + hidden.map(d => d.id + ' ' + total(d)).join(', '))

fs.writeFileSync(path.join(OUT, 'chayen-decks.json'), JSON.stringify({ sample, decks: deckOut }))
fs.writeFileSync(path.join(OUT, 'chayen-cards.json'), JSON.stringify(cards.map(c => [c.w, c.l, c.d, c.t])))
console.log(`[chayen] ${sample ? 'SAMPLE data (no CSV yet)' : 'from CSV'}: ${deckOut.length} decks, ${cards.length} cards`)
if (problems.length) { console.log(`[chayen] ${problems.length} problems:`); for (const p of problems.slice(0, 40)) console.log('  - ' + p) }
