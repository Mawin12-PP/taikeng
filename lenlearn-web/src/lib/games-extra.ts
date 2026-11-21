import { pack, packObj } from './data'
import type { FilterDef, GameDef, Hint, MetroStation, Option, Question, WordleRow } from './types'
import { pick, shuffle } from './util'
import { hasVoice, waitVoices } from './audio'

const GENRE_TH: Record<string, string> = {
  'thai-rock': 'ร็อกไทย', indy: 'อินดี้', 't-pop': 'T-Pop', isan: 'ลูกทุ่ง/อีสาน', 'luk-thung': 'ลูกทุ่ง/อีสาน', lukthung: 'ลูกทุ่ง/อีสาน',
  'phua-cheewit': 'เพื่อชีวิต', 'hip-hop': 'ฮิปฮอป', rock: 'ร็อก', 'luk-krung': 'ลูกกรุง', 'k-pop': 'K-Pop', western: 'สากล',
}
const GENRES = ['thai-rock', 'indy', 't-pop', 'lukthung', 'phua-cheewit', 'hip-hop', 'luk-krung', 'k-pop', 'western']
const LANG_TH: Record<string, string> = { th: 'ไทย', en: 'อังกฤษ', kr: 'เกาหลี' }
const KIND_TH: Record<string, string> = { band: 'วงดนตรี', solo: 'เดี่ยว', duo: 'คู่', group: 'กลุ่ม' }
const VOCAL_TH: Record<string, string> = { 'male-vocal': 'เสียงชาย', 'female-vocal': 'เสียงหญิง', mixed: 'ชายหญิง' }
const ERAS = ['80s', '90s', '2000s', '2010s', '2020s']
const H = (text: string): Hint => ({ text })
const take = <T,>(arr: T[], n: number, rnd: () => number) => shuffle(arr, rnd).slice(0, n)
const sameGenre = (a: string, b: string) => (a === 'lukthung' ? 'luk-thung' : a) === (b === 'lukthung' ? 'luk-thung' : b)

export const LEVELS = [
  { value: 'easy', label: 'ง่าย · ฟังช่วงสุ่ม 20 วิ' },
  { value: 'medium', label: 'กลาง · ฟังช่วงสุ่ม 10 วิ' },
  { value: 'hard', label: 'ยาก · ฟังช่วงสุ่ม 3.5 วิ' },
]
// fame tiers: the older data says mega-hit / popular, the curated K-pop and later lists say S / A (S ~ mega-hit, A ~ popular)
const TOP_FAME = ['mega-hit', 'S']
const EASY_FAME = ['mega-hit', 'popular', 'S', 'A']
export const levelFilter = (): FilterDef => ({
  key: 'level', label: 'ระดับความยาก', options: LEVELS,
  test: (x, v) => (v === 'easy' ? isEasySong(x) : v === 'hard' ? !TOP_FAME.includes(x.fame) : true),
})
export type Level = 'easy' | 'medium' | 'hard'
// Music plays on easy only for now: no level choice, easy-level songs (mega-hit and popular), easy clip lengths. false reopens all levels.
export const EASY_ONLY = true
const isEasySong = (t: any) => EASY_FAME.includes(t.fame)
export const openMusic = (songs: any[]) => (EASY_ONLY ? songs.filter(isEasySong) : songs)
export function levelOf(t: any, sel?: Record<string, string[]>): Level {
  if (EASY_ONLY) return 'easy'
  const l = sel?.level
  if (l && l.length === 1) return l[0] as Level
  return TOP_FAME.includes(t.fame) ? 'easy' : EASY_FAME.includes(t.fame) ? 'medium' : 'hard'
}
export const LEVEL_TH: Record<Level, string> = { easy: 'ง่าย', medium: 'กลาง', hard: 'ยาก' }
// Every level plays a random part of the 30 second preview; the level sets how long that part is.
// (The data does not say where the hook is, so the position is random rather than "the chorus".)
const WINDOW: Record<Level, number> = { easy: 20, medium: 10, hard: 3.5 }
export function clipFor(t: any, sel: Record<string, string[]> | undefined, rnd: () => number) {
  const lv = levelOf(t, sel)
  const dur = WINDOW[lv]
  const start = Math.round(rnd() * (30 - dur) * 2) / 2
  return { lv, start, dur, note: 'ฟังช่วงสุ่ม ' + dur + ' วินาที (เริ่มวินาทีที่ ' + start + ')' }
}
export function linesFor(text: string, lv: Level, rnd: () => number) {
  const lines = String(text).split('\n').filter(Boolean)
  if (lv === 'easy' || lines.length <= 1) return lines
  if (lv === 'medium') return lines.slice(0, Math.min(2, lines.length))
  return [lines[Math.floor(rnd() * lines.length)]]
}
const musicFilters = (): FilterDef[] => [
  ...(EASY_ONLY ? [] : [levelFilter()]),
  { key: 'artist', label: 'ศิลปิน', options: [], test: (x, v) => x.artist === v, search: { of: x => x.artist, placeholder: 'พิมพ์ชื่อศิลปินเพื่อเพิ่ม' } },
  { key: 'genre', label: 'แนวเพลง', options: GENRES.map(v => ({ value: v, label: GENRE_TH[v] })), test: (x, v) => sameGenre(x.genre, v) },
  { key: 'era', label: 'ยุคที่ปล่อย', options: ERAS.map(v => ({ value: v, label: v })), test: (x, v) => x.era === v },
]
const trackOptions = (all: any[]): Option[] => all.map(t => ({ value: t.id, label: t.title, sub: t.artist, aliases: [t.artist], group: t.artist }))
const song = (t: any) => t.title + ' — ' + t.artist

/* ---------------- Music Wordle ---------------- */
const COLS = ['ศิลปิน', 'แนว', 'ยุค', 'ภาษา', 'ประเภท', 'เสียงร้อง']
function gradeSong(g: any, t: any): WordleRow {
  const era = (a: string, b: string): 'g' | 'y' | 'x' => {
    if (a === b) return 'g'
    return Math.abs(ERAS.indexOf(a) - ERAS.indexOf(b)) === 1 ? 'y' : 'x'
  }
  const eq = (a: string, b: string): 'g' | 'x' => (a === b ? 'g' : 'x')
  return {
    title: g.title + ' — ' + g.artist,
    cells: [
      { k: COLS[0], v: g.artist, s: eq(g.artist, t.artist) },
      { k: COLS[1], v: GENRE_TH[g.genre] ?? g.genre, s: sameGenre(g.genre, t.genre) ? 'g' : 'x' },
      { k: COLS[2], v: g.era, s: era(g.era, t.era) },
      { k: COLS[3], v: LANG_TH[g.lang] ?? g.lang, s: eq(g.lang, t.lang) },
      { k: COLS[4], v: KIND_TH[g.kind] ?? g.kind, s: eq(g.kind, t.kind) },
      { k: COLS[5], v: VOCAL_TH[g.vocal] ?? g.vocal, s: eq(g.vocal, t.vocal) },
    ],
  }
}
export { musicFilters }
export const musicWordle: GameDef = {
  id: 'music-wordle', category: 'music', title: 'Music Wordle', tagline: 'ทายเพลงด้วยช่องสีหกมิติ', icon: 'grid',
  status: 'live', timer: 120, input: 'search',
  how: 'พิมพ์ทายชื่อเพลงได้ 6 ครั้ง ทุกครั้งที่ผิดจะบอกว่าศิลปิน แนว ยุค ภาษา ประเภท และเสียงร้องตรง (เขียว) ใกล้เคียง (เหลือง) หรือไม่ตรง (เทา)',
  filters: musicFilters(),
  load: async () => { const all = await pack('music'); return { pool: openMusic(all), ctx: { all, options: trackOptions(all) } } },
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const byId = new Map<string, any>(ctx.all.map((x: any) => [x.id, x]))
    const free = pick(['genre', 'era', 'lang', 'kind'], rnd)
    const freeText: Record<string, string> = {
      genre: 'แนวเพลงคือ ' + (GENRE_TH[t.genre] ?? t.genre), era: 'ยุคที่ปล่อยคือ ' + t.era,
      lang: 'ภาษาของเพลงคือ' + (LANG_TH[t.lang] ?? t.lang), kind: 'ศิลปินเป็น' + (KIND_TH[t.kind] ?? t.kind),
    }
    return {
      id: t.id,
      stage: { prompt: 'เพลงปริศนาคือเพลงอะไร', note: 'ทายได้ ' + ({ easy: 6, medium: 5, hard: 4 } as Record<Level, number>)[levelOf(t, sel)] + ' ครั้ง ดูช่องสีเพื่อบีบวง', clip: t.audio },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลงที่คิดว่าใช่' },
      answers: [t.id], attempts: ({ easy: 6, medium: 5, hard: 4 } as Record<Level, number>)[levelOf(t, sel)],
      wordle: { cols: COLS, grade: (v: string) => { const g = byId.get(v); return g ? gradeSong(g, t) : null } },
      reveal: { answer: song(t), image: t.cover, note: 'ปี ' + t.year },
      hints: [H(freeText[free]), { text: 'เปิดเสียงเพลง 2 วินาที', clip: true }],
    } as Question
  }),
}

/* ---------------- Karaoke Mode ---------------- */
export const karaoke: GameDef = {
  id: 'karaoke', category: 'music', title: 'Karaoke Mode', tagline: 'ฟังดนตรีที่ลดเสียงร้อง ทายชื่อเพลง', icon: 'mic',
  status: 'soon', soonReason: 'กำลังปรับปรุงเสียงดนตรี', timer: 40, input: 'search',
  how: 'ฟังเพลงที่ตัดเสียงร้องส่วนใหญ่ออกแล้ว เหลือเสียงดนตรี แล้วทายชื่อเพลง (ตัดเสียงด้วยวิธี center-cut จึงอาจเหลือเสียงร้องจางๆ)',
  filters: musicFilters(),
  load: async () => {
    const [all, ids] = await Promise.all([pack('music'), pack('karaoke')])
    const have = new Set<string>(ids as any)
    return { pool: all.filter((t: any) => have.has(t.id)), ctx: { options: trackOptions(all) } }
  },
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const c = clipFor(t, sel, rnd)
    return {
    id: t.id,
    stage: { prompt: 'ดนตรีนี้คือเพลงอะไร', audio: { src: '/audio/karaoke/' + t.id + '.mp3', start: c.start, dur: c.dur }, note: c.note },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
    answers: [t.id], reveal: { answer: song(t), image: t.cover, note: 'ปี ' + t.year },
    hints: [H('ปีที่ปล่อย ' + t.year + ' · แนว ' + (GENRE_TH[t.genre] ?? t.genre)), H('ศิลปิน: ' + t.artist)],
  }}),
}

/* ---------------- Mashup Chaos ---------------- */
export const mashup: GameDef = {
  id: 'mashup', category: 'music', title: 'Mashup Chaos', tagline: 'ทายสองเพลงที่เล่นซ้อนกัน', icon: 'layers',
  status: 'live', timer: 50, input: 'search',
  how: 'ฟังสองเพลงที่เปิดพร้อมกัน แล้วเลือกชื่อเพลงทั้งสอง ถูกเพลงละ 5 คะแนน ถูกครบคู่ 10 คะแนน',
  filters: musicFilters(),
  load: async () => {
    const [all, pv] = await Promise.all([pack('music'), pack('previews').catch(() => [])])
    return { pool: openMusic(all), ctx: { options: trackOptions(all), previews: new Set<string>(pv as any[]) } }
  },
  build: (pool, ctx, n, rnd, sel) => {
    const out: Question[] = []
    const used = shuffle(pool, rnd)
    for (let i = 0; i + 1 < used.length && out.length < n; i += 2) {
      const a = used[i], b = used[i + 1]
      if (a.artist === b.artist) continue
      const c = clipFor(a, sel, rnd)
      out.push({
        id: a.id + '+' + b.id,
        stage: { prompt: 'สองเพลงนี้คือเพลงอะไร', mix: [a.audio, b.audio], mixWin: { start: c.start, dur: c.dur }, mixLocal: ctx.previews.has(a.id) && ctx.previews.has(b.id) ? ['/audio/previews/' + a.id + '.mp3', '/audio/previews/' + b.id + '.mp3'] : undefined, note: c.note },
        input: { type: 'search2', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
        answers: [a.id, b.id], split: true,
        reveal: { answer: song(a) + '  +  ' + song(b) },
        hints: [H('ศิลปิน: ' + a.artist + ' และ ' + b.artist), { text: 'แยกเพลงที่ 1 ไว้ลำโพงซ้าย เพลงที่ 2 ไว้ลำโพงขวา (ใส่หูฟังจะชัดที่สุด) และฟังแยกทีละเพลงได้', solo: true, pan: true }],
      })
    }
    return out
  },
}

/* ---------------- Deadpan TTS ---------------- */
export const deadpan: GameDef = {
  id: 'deadpan', category: 'music', title: 'Deadpan TTS', tagline: 'บอทอ่านเนื้อเพลงเสียงเรียบ', icon: 'bot',
  status: 'live', timer: 45, input: 'search',
  how: 'ฟังบอทอ่านเนื้อเพลงด้วยน้ำเสียงเรียบ ไม่มีทำนอง แล้วทายชื่อเพลง อ่านท่อนฮุกเต็ม (ใช้เสียงอ่านจาก Google ถ้าใช้ไม่ได้จะใช้เสียงของเครื่อง)',
  filters: musicFilters(),
  load: async () => {
    await waitVoices()
    const all = await pack('music')
    const pool = openMusic(all).filter((t: any) => t.hook && (t.lang === 'th' || t.lang === 'en'))
    return { pool, ctx: { options: trackOptions(all), thVoice: hasVoice('th') } }
  },
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const lines = linesFor(t.hook, levelOf(t, sel), rnd)
    return {
      id: t.id,
      stage: {
        prompt: 'บอทกำลังอ่านเนื้อเพลง เพลงอะไร',
        // Google's text-to-speech reads Thai on every device; the browser voice is the fallback when it is blocked
        audio: { src: 'https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=' + (t.lang === 'th' ? 'th' : 'en') + '&q=' + encodeURIComponent(lines.join(' ').slice(0, 190)) },
        tts: { text: lines.join(' '), lang: t.lang === 'th' ? 'th-TH' : 'en-US', rate: 0.95, pitch: 0.4 },
        note: levelOf(t, sel) === 'easy' ? 'อ่านท่อนฮุกเต็ม' : levelOf(t, sel) === 'medium' ? 'อ่าน 2 บรรทัดแรก' : 'อ่านแค่ 1 บรรทัด',
      },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
      answers: [t.id], reveal: { answer: song(t), image: t.cover, note: 'ปี ' + t.year },
      hints: [H('บรรทัดแรกของเนื้อร้อง: ' + lines[0]), H('ศิลปิน: ' + t.artist)],
    } as Question
  }),
}

/* ---------------- Picture Reveal ---------------- */
export const pictureReveal: GameDef = {
  id: 'picture-reveal', category: 'other', title: 'Picture Reveal', tagline: 'ค่อยๆ เปิดภาพ แล้วทายคำ', icon: 'image',
  status: 'live', timer: 40, input: 'search',
  how: 'เลือกรูปแบบเปิดภาพได้ (จิ๊กซอว์ที่แตะเปิดเอง ภาพเบลอ หรือซูมถอยที่ค่อยๆ ชัดขึ้นตามเวลา) เลือกหลายแบบจะสุ่ม ยิ่งตอบเร็วยิ่งดี รูปทั้งหมดค้นจาก Wikimedia Commons และผ่านการตรวจว่าตรงกับคำตอบ',
  filters: [{
    key: 'cat', label: 'หมวดภาพ',
    options: [['Anime & Manga', 'อนิเมะ/มังงะ'], ['K-Pop & T-Pop Idols', 'ไอดอล'], ['Thai Celebs & Artists', 'คนดังไทย'], ['Movies & Series', 'ภาพยนตร์/ซีรีส์'], ['Animals & Viral Creatures', 'สัตว์']].map(([value, label]) => ({ value, label })),
    test: (x, v) => x.cat === v,
  }, {
    key: 'mode', label: 'รูปแบบเปิดภาพ · เลือกหลายแบบจะสุ่มระหว่างที่เลือก',
    options: [{ value: 'jigsaw', label: 'จิ๊กซอว์ (แตะเปิดเอง)' }, { value: 'unblur', label: 'ภาพเบลอ' }, { value: 'zoom', label: 'ซูมถอย' }],
    test: () => true, // only picks how the picture is shown, never narrows the pool
  }],
  load: async () => {
    const all = await pack('pictures')
    const options: Option[] = all.map((p: any) => ({ value: p.id, label: p.a.replace(/\s*\(.*\)\s*$/, ''), sub: (p.a.match(/\((.*)\)/)?.[1] ?? ''), aliases: p.aliases }))
    return { pool: all, ctx: { options } }
  },
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(p => ({
    id: p.id,
    stage: { prompt: 'ภาพนี้คืออะไร', image: p.img, imageClass: 'photo', reveal: { mode: pick((sel?.mode?.length ? sel.mode : ['jigsaw', 'unblur', 'zoom']) as ('jigsaw' | 'unblur' | 'zoom')[], rnd), seed: Math.floor(rnd() * 1e9) } },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์คำตอบ' },
    answers: [p.id], reveal: { answer: p.a, note: p.cat },
    hints: [H(p.hint), { text: 'เปิดภาพเพิ่มให้ทันที', boost: true }],
  })),
}

/* ---------------- Landmark to Station ---------------- */
const LM_TYPE: Record<string, string> = { university: 'มหาวิทยาลัย', shopping_mall: 'ห้างสรรพสินค้า', shopping_market: 'ตลาด', park: 'สวนสาธารณะ', lifestyle_hub: 'ย่านไลฟ์สไตล์', monument: 'อนุสาวรีย์', temple: 'วัด', shrine: 'ศาลเจ้า', museum: 'พิพิธภัณฑ์', bus_terminal: 'สถานีขนส่ง', convention_center: 'ศูนย์ประชุม', nature: 'ธรรมชาติ', hospital: 'โรงพยาบาล', pier: 'ท่าเรือ', airport: 'ท่าอากาศยาน', railway_hub: 'สถานีรถไฟ' }
export const landmarkStation: GameDef = {
  id: 'landmark-station', category: 'transit', title: 'Landmark to Station', tagline: 'สถานที่ดัง ทายสถานีใกล้สุด', icon: 'landmark',
  status: 'live', timer: 35, input: 'search',
  how: 'ดูชื่อสถานที่ (และรูปถ้ามี) แล้วทายว่าสถานีรถไฟฟ้าที่ใกล้ที่สุดคือสถานีอะไร',
  load: async () => {
    const [lm, st] = await Promise.all([pack('station-landmarks'), pack('stations')])
    const seen = new Set<string>()
    const options: Option[] = []
    for (const s of st) if (!seen.has(s.th)) { seen.add(s.th); options.push({ value: s.th, label: s.th, sub: s.en }) }
    return { pool: lm, ctx: { options } }
  },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(l => ({
    id: l.id,
    stage: { prompt: 'สถานีรถไฟฟ้าที่ใกล้ที่สุดของสถานที่นี้คือ', text: l.name, image: l.img ?? undefined, imageClass: 'photo', sub: LM_TYPE[l.type] ? 'ประเภท: ' + LM_TYPE[l.type] : undefined },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อสถานี' },
    answers: [l.station], reveal: { answer: l.station, note: l.line + ' · ห่างประมาณ ' + l.dist + ' เมตร' },
    hints: [H('อยู่บน' + l.line), H(l.clue + ' (ห่างประมาณ ' + l.dist + ' เมตร)')],
  })),
}

/* ---------------- Border Chain ---------------- */
function bfs(adj: Map<string, string[]>, a: string, b: string): string[] {
  const prev = new Map<string, string | null>([[a, null]])
  const q = [a]
  while (q.length) {
    const c = q.shift() as string
    if (c === b) break
    for (const n of adj.get(c) ?? []) if (!prev.has(n)) { prev.set(n, c); q.push(n) }
  }
  const path: string[] = []
  for (let c: string | null | undefined = b; c; c = prev.get(c)) path.unshift(c)
  return path[0] === a ? path : []
}
const CONTINENT_TH: Record<string, string> = { Asia: 'เอเชีย', Europe: 'ยุโรป', Africa: 'แอฟริกา', Americas: 'อเมริกา', Oceania: 'โอเชียเนีย' }
export const borderChain: GameDef = {
  id: 'border-chain', category: 'geo', title: 'Border Chain', tagline: 'ต่อจังหวัดหรือประเทศที่ติดกันให้ถึงปลายทาง', icon: 'link',
  status: 'live', timer: 100, input: 'map',
  how: 'ระบบสุ่มต้นทางและปลายทาง คุณพิมพ์ชื่อพื้นที่ระหว่างทางที่มีเขตแดนติดกับพื้นที่ใดก็ได้ที่ต่อไว้แล้ว (ไม่ต้องติดกับต้นทางอย่างเดียว) ไปทีละพื้นที่จนต่อถึงปลายทาง ไม่ต้องพิมพ์ปลายทาง ก้าวผิดได้ 5 ครั้ง เลือกหมวดได้ 2 แบบ คือ จังหวัดไทย หรือ ประเทศทั่วโลก (ไม่รวมประเทศเกาะ) ไม่เลือกคือสุ่มทั้งสองหมวด',
  filters: [
    {
      key: 'kind', label: 'หมวด',
      options: [{ value: 'province', label: 'จังหวัดไทย' }, { value: 'country', label: 'ประเทศทั่วโลก' }],
      test: (x, v) => x.kind === v,
    },
    {
      key: 'continent', label: 'ทวีป (เฉพาะหมวดประเทศ)',
      options: Object.entries(CONTINENT_TH).filter(([k]) => k !== 'Oceania').map(([value, label]) => ({ value, label })),
      test: (x, v) => x.kind === 'country' && x.region === v,
    },
  ],
  load: async () => {
    const [ps, cs, wm] = await Promise.all([pack('provinces'), pack('countries'), packObj<any>('world-countries')])
    const provAdj = chainAdj(ps)
    const provinces = ps.filter((p: any) => (provAdj.get(p.th) ?? []).length > 0).map((p: any) => ({ ...p, kind: 'province', key: p.th }))
    const inMap = new Set<string>(wm.countries.map((c: any) => c.id))
    const nodes = cs.filter((c: any) => inMap.has(c.id)).map((c: any) => ({ ...c, adj: (c.adj ?? []).filter((a: string) => inMap.has(a)) }))
    const worldAdj = new Map<string, string[]>()
    for (const c of nodes) worldAdj.set(c.id, [])
    for (const c of nodes) for (const a of c.adj) { if (worldAdj.has(a)) { worldAdj.get(c.id)!.push(a); if (!worldAdj.get(a)!.includes(c.id)) worldAdj.get(a)!.push(c.id) } }
    const countries = nodes.filter((c: any) => (worldAdj.get(c.id) ?? []).length > 0).map((c: any) => ({ ...c, kind: 'country', key: c.id }))
    return { pool: [...provinces, ...countries], ctx: { provAdj, worldAdj, names: Object.fromEntries(nodes.map((c: any) => [c.id, c.th])) } }
  },
  build: (pool, ctx, n, rnd) => {
    const out: Question[] = []
    const byKind = { province: pool.filter(x => x.kind === 'province'), country: pool.filter(x => x.kind === 'country') }
    const kinds = (['province', 'country'] as const).filter(k => byKind[k].length > 1)
    let tries = 0
    while (kinds.length && out.length < n && tries++ < 1000) {
      const kind = pick([...kinds], rnd)
      const world = kind === 'country'
      const list = byKind[kind]
      const a = pick(list, rnd), b = pick(list, rnd)
      if (a.key === b.key) continue
      const adj: Map<string, string[]> = world ? ctx.worldAdj : ctx.provAdj
      const path = bfs(adj, a.key, b.key)
      if (path.length < 3 || path.length > 6) continue
      const id = kind + ':' + a.key + '>' + b.key
      if (out.some(q => q.id === id)) continue
      const nm = (k: string): string => (world ? ctx.names[k] : k)
      out.push({
        id,
        stage: { prompt: 'ต่อ' + (world ? 'ประเทศ' : 'จังหวัด') + 'ที่ติดกัน จาก ' + nm(a.key) + ' ไป ' + nm(b.key), note: 'ต้องผ่านอย่างน้อย ' + (path.length - 2) + ' ' + (world ? 'ประเทศ' : 'จังหวัด') + ' ไม่ต้องพิมพ์ปลายทาง' },
        input: world ? { type: 'chain', start: a.key, end: b.key, mode: 'country', names: ctx.names } : { type: 'chain', start: a.key, end: b.key },
        answers: [], reveal: { answer: path.map(nm).join(' → '), note: 'เส้นทางที่สั้นที่สุด ผ่าน ' + (path.length - 2) + ' ' + (world ? 'ประเทศ' : 'จังหวัด') },
        hints: [{}, {}],
      })
    }
    return out
  },
}
export const chainAdj = (ps: any[]) => {
  const adj = new Map<string, string[]>()
  for (const p of ps) adj.set(p.th, [])
  for (const p of ps) for (const a of p.adj) { if (adj.has(a)) { adj.get(p.th)!.push(a); if (!adj.get(a)!.includes(p.th)) adj.get(a)!.push(p.th) } }
  return adj
}
export { bfs }

/* ---------------- Target Radar ---------------- */
export const targetRadar: GameDef = {
  id: 'target-radar', category: 'geo', title: 'Target Radar', tagline: 'ดูภาพ แล้วปักหมุดบนแผนที่เปล่า', icon: 'map-pin',
  status: 'live', timer: 60, input: 'map',
  how: 'ดูรูปสถานที่ แล้วปักหมุดบนแผนที่เปล่าให้ใกล้ตำแหน่งจริงที่สุด คะแนน 0–10 ตามระยะห่าง เลือกหมวดได้ 2 แบบ คือ สถานที่ในไทย (แผนที่จังหวัด) หรือ สถานที่ทั่วโลก (แผนที่โลก) ไม่เลือกคือสุ่มทั้งสองหมวด ซูมและเลื่อนแผนที่ได้',
  filters: [
    {
      key: 'kind', label: 'หมวด',
      options: [{ value: 'thai', label: 'สถานที่ในไทย' }, { value: 'world', label: 'สถานที่ทั่วโลก' }],
      test: (x, v) => x.kind === v,
    },
    {
      key: 'continent', label: 'ทวีป (เฉพาะหมวดทั่วโลก)',
      options: Object.entries(CONTINENT_TH).map(([value, label]) => ({ value, label })),
      test: (x, v) => x.kind === 'world' && (x.continent === v || x.region === v),
    },
  ],
  load: async () => {
    const [ls, th] = await Promise.all([pack('landmarks'), pack('thai-landmarks').catch(() => [])])
    const world = ls.filter((l: any) => typeof l.lat === 'number' && typeof l.lon === 'number').map((l: any) => ({ ...l, kind: 'world' }))
    const thai = (th as any[]).filter(l => typeof l.lat === 'number' && typeof l.lon === 'number' && l.photo).map(l => ({ ...l, kind: 'thai' }))
    return { pool: [...thai, ...world], ctx: {} }
  },
  build: (pool, _c, n, rnd) => {
    // both categories are drawn at random with equal odds, so the Thai places are not drowned by the world ones
    const thai = shuffle(pool.filter(l => l.kind === 'thai'), rnd), world = shuffle(pool.filter(l => l.kind === 'world'), rnd)
    const mixed: any[] = []
    while (mixed.length < n && (thai.length || world.length)) {
      const useThai = thai.length > 0 && (world.length === 0 || rnd() < 0.5)
      mixed.push(useThai ? thai.pop() : world.pop())
    }
    return mixed.map((l): Question => l.kind === 'thai' ? {
      id: l.id,
      stage: { prompt: 'ปักหมุดตำแหน่งของสถานที่นี้ในประเทศไทย', image: l.photo, imageClass: 'photo' },
      input: { type: 'pin', lat: l.lat, lon: l.lon, label: l.th, thai: true },
      answers: [], reveal: { answer: l.th + (l.en ? ' (' + l.en + ')' : ''), note: l.region ?? '' },
      hints: [H('จังหวัด: ' + (l.region ?? '-')), H(l.clue ?? ('อยู่ซีก' + (l.lat >= 15 ? 'เหนือ' : 'ใต้') + 'ของละติจูด 15 องศาเหนือ'))],
    } : {
      id: l.id,
      stage: { prompt: 'ปักหมุดตำแหน่งของสถานที่นี้', image: l.photo, imageClass: 'photo' },
      input: { type: 'pin', lat: l.lat, lon: l.lon, label: l.th },
      answers: [], reveal: { answer: l.th + ' (' + l.en + ')', note: l.country ?? '' },
      hints: [H('ประเทศ: ' + (l.country ?? '-') + ' · ทวีป: ' + (l.continent ?? '-')), H('อยู่ซีก' + (l.lat >= 0 ? 'โลกเหนือ' : 'โลกใต้') + ' และ' + (l.lon >= 0 ? 'ตะวันออก' : 'ตะวันตก') + 'ของเส้นเมริเดียนแรก')],
    })
  },
}

/* ---------------- Metro Connect ---------------- */
const IX_COLOR = (name: string): string => {
  if (name.includes('ARL')) return '#8B1D41'
  if (name.includes('SRT')) return '#ED1B24'
  if (name.includes('ชมพู')) return '#F05A94'
  if (name.includes('เหลือง')) return '#FFD100'
  if (name.includes('ม่วง')) return '#7A2582'
  if (name.includes('ทอง')) return '#B58A2B'
  if (name.includes('BTS สายสีลม') || name.includes('ศาลาแดง')) return '#008559'
  if (name.startsWith('BTS')) return '#7AC143'
  return '#193E94'
}
export const metroConnect: GameDef = {
  id: 'metro-connect', category: 'transit', title: 'Metro Connect', tagline: 'ลากชื่อสถานีมาเติมบนสายรถไฟฟ้า', icon: 'route',
  status: 'live', timer: 90, input: 'drag',
  how: 'ระบบสุ่มสถานี 6 สถานีติดกันบนสายที่เลือก วาดเป็นแผนผังสายที่ไม่มีชื่อ (เหลือสถานีแรก) ลากชื่อสถานีที่ปนกันอยู่ด้านล่างไปวางบนวงกลมบนเส้นตรงให้ถูกลำดับ วางผิดได้ 3 ครั้ง',
  filters: [{
    key: 'line', label: 'สายรถไฟฟ้า',
    options: ['BTS สายสุขุมวิท', 'BTS สายสีลม', 'MRT สายสีน้ำเงิน', 'MRT สายสีม่วง', 'MRT สายสีเหลือง', 'MRT สายสีชมพู', 'Airport Rail Link', 'SRT สายสีแดงเข้ม'].map(v => ({ value: v, label: v })),
    test: (x, v) => x.line === v,
  }],
  load: async () => {
    const st = await pack('stations')
    const lines = new Map<string, any[]>()
    for (const s of st) { if (!lines.has(s.line)) lines.set(s.line, []); lines.get(s.line)!.push(s) }
    for (const arr of lines.values()) arr.sort((a, b) => a.seq - b.seq)
    // a line is playable when it has 6+ stations; the pool is the stations of those lines
    const pool = st.filter((s: any) => (lines.get(s.line)?.length ?? 0) >= 6)
    return { pool, ctx: { lines } }
  },
  build: (pool, ctx, n, rnd) => {
    const have = Array.from(new Set(pool.map((s: any) => s.line)))
    const out: Question[] = []
    // one long straight line, evenly spaced (x, y in %); labels alternate above and below the line
    const SPOT: [number, number][] = [[9, 50], [26, 50], [43, 50], [60, 50], [77, 50], [94, 50]]
    for (let i = 0; i < n * 3 && out.length < n; i++) {
      const line = pick(have as string[], rnd)
      const arr: any[] = ctx.lines.get(line)
      const N = 6
      const start = Math.floor(rnd() * (arr.length - N + 1))
      let run = arr.slice(start, start + N)
      if (rnd() < 0.5) run = run.slice().reverse() // either direction of travel
      const key = line + start + (run[0] === arr[start] ? 'f' : 'r')
      if (out.some(q => q.id === key)) continue
      const stations: MetroStation[] = run.map((s, k) => ({
        id: s.id, th: s.th.replace('สถานี', ''), color: s.color,
        ix: Array.from(new Set((s.ix as string[]).map(IX_COLOR))).filter((c2: string) => c2.toLowerCase() !== String(s.color).toLowerCase()),
        x: SPOT[k][0], y: SPOT[k][1],
      }))
      out.push({
        id: key,
        stage: { prompt: 'วางชื่อสถานีให้ถูกลำดับบน ' + line, note: 'สถานีแรกคือ ' + stations[0].th + ' ลากชื่อไปวางบนวงกลม หรือแตะชื่อแล้วแตะวงกลม' },
        input: { type: 'metro', stations, color: run[0].color, line },
        answers: [], reveal: { answer: stations.map(s => s.th).join(' → '), note: line },
        hints: [{}, {}],
      })
    }
    return out
  },
}

export const EXTRA_GAMES: GameDef[] = [karaoke, musicWordle, mashup, deadpan, pictureReveal, landmarkStation, borderChain, targetRadar, metroConnect]
