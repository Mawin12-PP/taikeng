import { pack } from './data'
import { clipFor, levelOf, openMusic, linesFor, musicFilters, borderChain, deadpan, landmarkStation, mashup, metroConnect, musicWordle, pictureReveal, targetRadar } from './games-extra'
import type { Category, FilterDef, GameDef, Hint, Option, Question } from './types'
import { bearingDeg, dirName, haversineKm, hexToHsl, hslToHex, norm, pick, shuffle } from './util'

// colors are CSS variables from theme-c4.css, so they follow the chosen color theme
export const CATS: Record<Category, { title: string; blurb: string; icon: string; color: string; tint: string; shade: string; on: string }> = {
  geo: { title: 'ภูมิศาสตร์', blurb: 'ธง จังหวัด แลนด์มาร์กทั่วโลก', icon: 'map', color: 'var(--c-geo)', tint: 'var(--c-geo-t)', shade: 'var(--c-geo-s)', on: 'var(--c-geo-on)' },
  transit: { title: 'รถไฟฟ้า', blurb: 'สถานีและสายรถไฟฟ้า กทม.', icon: 'train', color: 'var(--c-transit)', tint: 'var(--c-transit-t)', shade: 'var(--c-transit-s)', on: 'var(--c-transit-on)' },
  music: { title: 'ทายเพลง', blurb: 'ฟังเพลง ทายชื่อ ทายยุค', icon: 'music', color: 'var(--c-music)', tint: 'var(--c-music-t)', shade: 'var(--c-music-s)', on: 'var(--c-music-on)' },
  logo: { title: 'โลโก้แบรนด์', blurb: 'โลโก้ สี และสัญลักษณ์แบรนด์', icon: 'tag', color: 'var(--c-logo)', tint: 'var(--c-logo-t)', shade: 'var(--c-logo-s)', on: 'var(--c-logo-on)' },
  word: { title: 'Word Games', blurb: 'เกมคำศัพท์อังกฤษ', icon: 'spell', color: 'var(--c-word)', tint: 'var(--c-word-t)', shade: 'var(--c-word-s)', on: 'var(--c-word-on)' },
  skill: { title: 'Skills & Grammar', blurb: 'ฟัง อ่าน แกรมม่า อังกฤษ', icon: 'book', color: 'var(--c-skill)', tint: 'var(--c-skill-t)', shade: 'var(--c-skill-s)', on: 'var(--c-skill-on)' },
  other: { title: 'อื่นๆ', blurb: 'เปิดภาพทายคำ และถอดเสียงคำต่างชาติ', icon: 'shapes', color: 'var(--c-other)', tint: 'var(--c-other-t)', shade: 'var(--c-other-s)', on: 'var(--c-other-on)' },
}

const REGION_TH: Record<string, string> = {
  Asia: 'เอเชีย', Europe: 'ยุโรป', Africa: 'แอฟริกา', Americas: 'อเมริกา', Oceania: 'โอเชียเนีย', Antarctic: 'แอนตาร์กติกา',
}
const GENRE_TH: Record<string, string> = {
  'thai-rock': 'ร็อกไทย', indy: 'อินดี้', 't-pop': 'T-Pop', isan: 'ลูกทุ่ง/อีสาน', 'luk-thung': 'ลูกทุ่ง/อีสาน', lukthung: 'ลูกทุ่ง/อีสาน',
  'phua-cheewit': 'เพื่อชีวิต', 'hip-hop': 'ฮิปฮอป', rock: 'ร็อก', 'luk-krung': 'ลูกกรุง', 'k-pop': 'K-Pop', western: 'สากล',
}
const H = (text: string): Hint => ({ text })

const continentFilter = (): FilterDef => ({
  key: 'continent', label: 'ทวีป',
  options: ['Asia', 'Europe', 'Africa', 'Americas', 'Oceania'].map(v => ({ value: v, label: REGION_TH[v] })),
  test: (x, v) => x.region === v || x.continent === v,
})
const tierFilter = (): FilterDef => ({
  key: 'tier', label: 'ความยาก',
  options: [{ value: 'Easy', label: 'ง่าย' }, { value: 'Medium', label: 'กลาง' }, { value: 'Hard', label: 'ยาก' }],
  test: (x, v) => x.tier === v,
})

const take = <T,>(arr: T[], n: number, rnd: () => number) => shuffle(arr, rnd).slice(0, n)
const first = (s: string, n = 1) => Array.from(s).slice(0, n).join('')

function splitPrompt(q: string) {
  const lines = q.split('\n')
  return { prompt: lines[0], text: lines.slice(1).join('\n') || undefined }
}

// ---------- geography ----------
const countryOptions = (cs: any[]): Option[] => cs.map(c => ({ value: c.id, label: c.th, sub: c.en, aliases: [c.en] }))
const landmarkOptions = (ls: any[]): Option[] => ls.map(l => ({ value: l.id, label: l.th, sub: l.en, aliases: [l.en] }))
const provinceOptions = (ps: any[]): Option[] => ps.map(p => ({ value: p.id, label: p.th, sub: p.en, aliases: [p.en] }))

const flagMaster: GameDef = {
  id: 'flag-master', category: 'geo', title: 'Flag Master', tagline: 'ดูธง ทายประเทศ', icon: 'flag',
  status: 'live', timer: 25, input: 'search', how: 'ดูภาพธงชาติ แล้วค้นหาและเลือกประเทศที่ถูกต้อง',
  filters: [continentFilter()],
  load: async () => { const all = await pack('countries'); return { pool: all, ctx: { options: countryOptions(all) } } },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(c => ({
    id: c.id,
    stage: { prompt: 'ธงนี้เป็นของประเทศอะไร', image: c.flag, imageClass: 'flag' },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อประเทศ' },
    answers: [c.id],
    reveal: { answer: c.th + ' (' + c.en + ')', note: c.capital ? 'เมืองหลวง: ' + c.capital : undefined },
    hints: [H('ทวีป: ' + (REGION_TH[c.region] ?? c.region)), H('เมืองหลวง: ' + (c.capital ?? '-'))],
  })),
}

const landmark: GameDef = {
  id: 'landmark', category: 'geo', title: 'Landmark', tagline: 'ดูภาพ ทายสถานที่ในไทยและทั่วโลก', icon: 'landmark',
  status: 'live', timer: 30, input: 'search',
  how: 'ดูรูปสถานที่สำคัญ แล้วพิมพ์ทายชื่อ เลือกได้ว่าจะเล่นสถานที่ในไทย สถานที่ทั่วโลก หรือสุ่มทั้งสองแบบ (เลือกทวีปได้เมื่อเล่นสถานที่ทั่วโลก)',
  filters: [
    { key: 'kind', label: 'หมวด', options: [{ value: 'thai', label: 'สถานที่ในไทย' }, { value: 'world', label: 'สถานที่ทั่วโลก' }], test: (x, v) => x.kind === v },
    { ...continentFilter(), label: 'ทวีป (เฉพาะหมวดทั่วโลก)', test: (x, v) => x.kind === 'world' && (x.region === v || x.continent === v) },
  ],
  load: async () => {
    const [world, thai] = await Promise.all([pack('landmarks'), pack('thai-landmarks').catch(() => [])])
    const all = [
      ...(thai as any[]).filter(l => l.photo).map(l => ({ ...l, kind: 'thai' })),
      ...(world as any[]).map(l => ({ ...l, kind: 'world' })),
    ]
    return { pool: all, ctx: { options: landmarkOptions(all) } }
  },
  build: (pool, ctx, n, rnd) => {
    // equal odds for the two kinds when neither is picked, so the Thai places are not drowned by the world ones
    const thai = shuffle(pool.filter(l => l.kind === 'thai'), rnd), world = shuffle(pool.filter(l => l.kind === 'world'), rnd)
    const mixed: any[] = []
    while (mixed.length < n && (thai.length || world.length)) {
      const useThai = thai.length > 0 && (world.length === 0 || rnd() < 0.5)
      mixed.push(useThai ? thai.pop() : world.pop())
    }
    return mixed.map((l): Question => ({
      id: l.id,
      stage: { prompt: l.kind === 'thai' ? 'สถานที่ในไทยนี้คืออะไร' : 'สถานที่นี้คืออะไร', image: l.photo, imageClass: 'photo' },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อสถานที่' },
      answers: [l.id],
      reveal: { answer: l.th + ' (' + l.en + ')', note: l.kind === 'thai' ? 'จังหวัด: ' + (l.region ?? '-') : 'ประเทศ: ' + (l.country ?? '-') },
      hints: l.kind === 'thai'
        ? [H('จังหวัด: ' + (l.region ?? '-')), H(l.clue ?? 'อยู่ในประเทศไทย')]
        : [H('ทวีป: ' + (REGION_TH[l.continent] ?? l.continent ?? '-')), H('ประเทศ: ' + (l.country ?? '-'))],
    }))
  },
}

const hintDistance: GameDef = {
  id: 'hint-distance', category: 'geo', title: 'Hint & Distance', tagline: 'ใบ้คำขวัญ ทายจังหวัด', icon: 'compass',
  status: 'live', timer: 45, input: 'search',
  how: 'อ่านคำขวัญที่ปิดชื่อจังหวัดไว้ แล้วทายจังหวัด ทายผิดจะบอกระยะทางและทิศทาง ทายได้ 5 ครั้ง',
  filters: [{
    key: 'region', label: 'ภาค',
    options: ['ภาคกลาง', 'ภาคเหนือ', 'ภาคตะวันออกเฉียงเหนือ', 'ภาคตะวันออก', 'ภาคตะวันตก', 'ภาคใต้'].map(v => ({ value: v, label: v })),
    test: (x, v) => x.region === v,
  }],
  load: async () => {
    const all = await pack('provinces')
    return { pool: all.filter((p: any) => p.slogan), ctx: { options: provinceOptions(all), all } }
  },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(p => ({
    id: p.id,
    stage: { prompt: 'คำขวัญนี้คือจังหวัดอะไร', text: p.slogan },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อจังหวัด' },
    answers: [p.id],
    attempts: 5,
    feedback: (v: string) => {
      const g = ctx.all.find((x: any) => x.id === v)
      if (!g) return null
      const km = Math.round(haversineKm(g.lat, g.lon, p.lat, p.lon))
      return g.th + ' อยู่ห่างไป ' + km.toLocaleString() + ' กม. ไปทาง' + dirName(bearingDeg(g.lat, g.lon, p.lat, p.lon))
    },
    reveal: { answer: p.th + ' (' + p.en + ')', note: p.region },
    hints: [H('ภูมิภาค: ' + p.region), H('ชื่อจังหวัดขึ้นต้นด้วย "' + first(p.th) + '"')],
  })),
}

// ---------- transit ----------
const nextStation: GameDef = {
  id: 'next-station', category: 'transit', title: 'Next Station', tagline: 'เติมสถานีที่หายไป', icon: 'train',
  status: 'live', timer: 25, input: 'search', how: 'ดูสถานีที่กำหนด แล้วทายสถานีก่อนหน้าหรือถัดไปบนสายเดียวกัน',
  filters: [{
    key: 'line', label: 'สายรถไฟฟ้า',
    options: ['BTS สายสุขุมวิท', 'BTS สายสีลม', 'BTS สายสีทอง', 'MRT สายสีน้ำเงิน', 'MRT สายสีม่วง', 'MRT สายสีเหลือง', 'MRT สายสีชมพู', 'Airport Rail Link', 'SRT สายสีแดงเข้ม', 'SRT สายสีแดงอ่อน'].map(v => ({ value: v, label: v })),
    test: (x, v) => x.line === v,
  }],
  load: async () => {
    const all = await pack('stations')
    const names = new Set(all.map((s: any) => s.th))
    const seen = new Set<string>()
    const options: Option[] = []
    for (const s of all) if (!seen.has(s.th)) { seen.add(s.th); options.push({ value: s.th, label: s.th, sub: s.en }) }
    const pool = all.filter((s: any) => (s.prev && names.has(s.prev)) || (s.next && names.has(s.next)))
    const lines = new Map<string, any[]>()
    for (const s of all) { if (!lines.has(s.line)) lines.set(s.line, []); lines.get(s.line)!.push(s) }
    for (const arr of lines.values()) arr.sort((a, b) => a.seq - b.seq)
    return { pool, ctx: { options, names, lines } }
  },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(s => {
    const dirs: ('prev' | 'next')[] = []
    if (s.prev && ctx.names.has(s.prev)) dirs.push('prev')
    if (s.next && ctx.names.has(s.next)) dirs.push('next')
    const d = pick(dirs, rnd)
    const ans: string = s[d]
    // strip of the line in its natural order (left to right = towards the last station), always 5 stations,
    // so "next" is the blank on the right of the current station and "previous" the blank on the left
    const arr: any[] = ctx.lines.get(s.line) ?? []
    const i = arr.findIndex(x => x.id === s.id)
    const j = arr.findIndex(x => x.th === ans)
    let strip: Question['stage']['strip']
    let dirNote: string | undefined
    if (i >= 0 && j >= 0 && Math.abs(i - j) === 1 && arr.length >= 5) {
      const from = Math.max(0, Math.min(arr.length - 5, Math.min(i, j) - 1 - Math.floor(rnd() * 2)))
      const idxs = [0, 1, 2, 3, 4].map(k => from + k)
      strip = { color: s.color, items: idxs.map(k => ({ label: k === j ? null : arr[k].th.replace('สถานี', ''), cur: k === i })) }
      dirNote = 'ซ้ายไปขวา = ไปทาง ' + arr[arr.length - 1].th.replace('สถานี', '')
    }
    return {
      id: s.id + d,
      stage: { prompt: d === 'next' ? 'สถานีถัดไปจากสถานีนี้คือ' : 'สถานีก่อนหน้าสถานีนี้คือ', text: s.th, sub: s.line, swatches: [s.color], strip, note: strip ? 'ดูสถานีข้างเคียงบนสายแล้วเติมช่องว่าง (' + dirNote + ')' : undefined },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อสถานี' },
      answers: [ans],
      reveal: { answer: ans, note: s.line },
      hints: [H('ชื่อสถานีมี ' + Array.from(ans.replace('สถานี', '')).length + ' ตัวอักษร (ไม่นับคำว่า สถานี)'), H('ขึ้นต้นด้วย "' + first(ans.replace('สถานี', ''), 2) + '"')],
    } as Question
  }),
}

// ---------- music ----------
const trackOptions = (all: any[]): Option[] => all.map(t => ({ value: t.id, label: t.title, sub: t.artist, aliases: [t.artist], group: t.artist }))
const loadPreviews = async () => new Set<string>(((await pack('previews').catch(() => [])) as any[]) ?? [])
const loadMusic = (base?: (t: any) => boolean) => async () => {
  const [all, previews] = await Promise.all([pack('music'), loadPreviews()])
  return { pool: openMusic(base ? all.filter(base) : all), ctx: { options: trackOptions(all), previews } }
}
const songAnswer = (t: any) => t.title + ' — ' + t.artist

const musicNormal: GameDef = {
  id: 'music-normal', category: 'music', title: 'ทายเพลงธรรมดา', tagline: 'ฟังคลิป ทายชื่อเพลง', icon: 'music',
  status: 'live', timer: 30, input: 'search', how: 'ฟังคลิปเพลง แล้วพิมพ์ทายชื่อเพลง ฟังซ้ำได้ไม่จำกัด',
  filters: musicFilters(), load: loadMusic(),
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const c = clipFor(t, sel, rnd)
    return {
    id: t.id,
    stage: { prompt: 'เพลงนี้ชื่ออะไร', audio: { src: t.audio, start: c.start, dur: c.dur }, note: c.note },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
    answers: [t.id], reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year + ' · ' + (GENRE_TH[t.genre] ?? t.genre) },
    hints: [H('ยุค ' + t.era + ' · แนว ' + (GENRE_TH[t.genre] ?? t.genre)), H('ศิลปิน: ' + t.artist)],
  }}),
}

const distorted: GameDef = {
  id: 'music-distorted', category: 'music', title: 'Distorted Playback', tagline: 'เพลงเร่งหรือหน่วงความเร็ว', icon: 'audio-lines',
  status: 'live', timer: 35, input: 'search', how: 'ฟังเพลงที่ถูกเร่งหรือหน่วงความเร็ว (1.25 หรือ 0.8 เท่า) แล้วทายชื่อเพลง',
  filters: musicFilters(), load: loadMusic(),
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const lv = levelOf(t, sel)
    const pair = ({ easy: [1.25, 0.8], medium: [1.5, 0.65], hard: [1.8, 0.5] } as const)[lv]
    const c = clipFor(t, sel, rnd)
    const canReverse = ctx.previews.has(t.id) && lv !== 'easy' && rnd() < (lv === 'hard' ? 0.5 : 0.25)
    return {
    id: t.id,
    stage: { prompt: canReverse ? 'เพลงนี้ถูกเล่นย้อนหลัง ชื่ออะไร' : 'เพลงนี้ถูกบิดความเร็ว ชื่ออะไร', audio: { src: t.audio, local: '/audio/previews/' + t.id + '.mp3', reverse: canReverse, rate: rnd() < 0.5 ? pair[0] : pair[1], start: c.start, dur: Math.min(c.dur, lv === 'easy' ? 20 : c.dur) }, note: canReverse ? 'เล่นย้อนกลับ' : undefined },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
    answers: [t.id], reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year },
    hints: [H('ศิลปิน: ' + t.artist), { text: 'ลดความเพี้ยนของเสียงลงครึ่งหนึ่ง', easier: true }],
  }}),
}

// Reversed clips are much harder to place than distorted ones, so every level hears a shorter window than the plain game.
const REVERSE_WIN = { easy: 12, medium: 7, hard: 4 } as const
const reverseSong: GameDef = {
  id: 'music-reverse', category: 'music', title: 'ทายเพลงย้อนหลัง', tagline: 'เพลงถูกเล่นถอยหลัง', icon: 'rewind',
  status: 'live', timer: 40, input: 'search', how: 'ฟังคลิปเพลงที่ถูกเล่นถอยหลังจากท้ายไปต้น แล้วทายชื่อเพลง ฟังช่วงสุ่ม 12 วินาที ฟังซ้ำได้ไม่จำกัด',
  filters: musicFilters(),
  load: loadMusic(),
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const lv = levelOf(t, sel)
    const dur = REVERSE_WIN[lv]
    const start = Math.round(rnd() * (30 - dur) * 2) / 2
    return {
    id: t.id,
    stage: { prompt: 'เพลงนี้ถูกเล่นย้อนหลัง ชื่ออะไร', audio: { src: t.audio, local: ctx.previews.has(t.id) ? '/audio/previews/' + t.id + '.mp3' : undefined, reverse: true, start, dur }, note: 'ฟังย้อนหลัง ' + dur + ' วินาที' },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
    answers: [t.id], reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year + ' · ' + (GENRE_TH[t.genre] ?? t.genre) },
    hints: [H('ยุค ' + t.era + ' · ศิลปิน: ' + t.artist), { text: 'เล่นช้าลงเล็กน้อยให้จับทำนองง่ายขึ้น', easier: true }],
  }}),
}

// Step-up: the clip starts at 1 second and the player may open it to 3 and then 5 seconds.
// Each step is one hint level, so the usual 10 / 7 / 4 points follow the step the answer came at.
const STEPS = [1, 3, 5]
const stepUp: GameDef = {
  id: 'music-stepup', category: 'music', title: 'ฟัง 1-3-5 วินาที', tagline: 'ฟังเพลงสั้นที่สุด ยิ่งสั้นยิ่งได้มาก', icon: 'timer',
  status: 'live', timer: 30, input: 'search',
  how: 'ฟังเพลง 1 วินาทีแล้วพิมพ์ทายชื่อเพลง ถ้ายังไม่รู้กดฟังยาวขึ้นเป็น 3 และ 5 วินาที ตอบได้ทุกเมื่อ ตอบถูกตอนฟัง 1 วิ ได้ 10 คะแนน 3 วิ ได้ 7 และ 5 วิ ได้ 4',
  filters: musicFilters(), load: loadMusic(),
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(t => {
    // skip the first seconds of the preview (often a fade-in) and keep 5 seconds of room after the start
    const start = 3 + Math.round(rnd() * 20 * 2) / 2
    return {
      id: t.id,
      stage: { prompt: 'เพลงนี้ชื่ออะไร', audio: { src: t.audio, local: ctx.previews.has(t.id) ? '/audio/previews/' + t.id + '.mp3' : undefined, start, dur: STEPS[0], steps: STEPS }, note: 'ตอบถูกตอนฟัง 1 วิ ได้ 10 · 3 วิ ได้ 7 · 5 วิ ได้ 4' },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
      answers: [t.id], reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year + ' · ' + (GENRE_TH[t.genre] ?? t.genre) },
      hints: [{ listen: STEPS[1] }, { listen: STEPS[2] }],
    } as Question
  }),
}

const crossTranslate: GameDef = {
  id: 'cross-translate', category: 'music', title: 'Cross-Translate', tagline: 'เนื้อเพลงที่ถูกแปลข้ามภาษา', icon: 'languages',
  status: 'live', timer: 40, input: 'search', how: 'อ่านเนื้อเพลงท่อนฮุกที่แปลข้ามภาษา แล้วทายชื่อเพลงต้นฉบับ',
  filters: musicFilters(), load: loadMusic((t: any) => !!t.tr && (t.lang === 'th' || t.lang === 'en')),
  build: (pool, ctx, n, rnd, sel) => take(pool, n, rnd).map(t => {
    const lv = levelOf(t, sel)
    return {
    id: t.id,
    stage: { prompt: 'เนื้อเพลงนี้ถูกแปลภาษา เพลงอะไร', text: linesFor(t.tr, lv, rnd).join('\n'), note: lv === 'easy' ? 'ท่อนฮุกเต็ม' : lv === 'medium' ? 'เห็นแค่ 2 บรรทัดแรก' : 'เห็นแค่ 1 บรรทัด' },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
    answers: [t.id], reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year },
    hints: [H('ภาษาต้นฉบับ: ' + (t.lang === 'th' ? 'ไทย' : 'อังกฤษ') + ' · ยุค ' + t.era), H('ศิลปิน: ' + t.artist)],
  }}),
}

const oddOne: GameDef = {
  id: 'music-odd', category: 'music', title: 'Odd One Out', tagline: 'หาเพลงที่ไม่เข้าพวก', icon: 'shapes',
  status: 'live', timer: 30, input: 'choice', how: 'มีเพลง 4 เพลง สามเพลงมีแนว ยุค หรือศิลปินเดียวกัน หาเพลงที่แปลกแยก',
  filters: musicFilters(), load: loadMusic(),
  build: (pool, ctx, n, rnd) => {
    const out: Question[] = []
    const guards = 200
    let tries = 0
    const crit: ('genre' | 'era' | 'artist')[] = ['genre', 'era', 'artist']
    const label: Record<string, string> = { genre: 'แนวเพลง', era: 'ยุคสมัย', artist: 'ศิลปิน' }
    while (out.length < n && tries++ < guards) {
      const c = pick(crit, rnd)
      const groups = new Map<string, any[]>()
      for (const t of pool) { const k = c === 'genre' && t.genre === 'lukthung' ? 'luk-thung' : t[c]; groups.set(k, [...(groups.get(k) ?? []), t]) }
      const big = [...groups.entries()].filter(([, v]) => v.length >= 3)
      if (!big.length) continue
      const [key, members] = pick(big, rnd)
      const same = take(members, 3, rnd)
      const others = pool.filter(t => (c === 'genre' && t.genre === 'lukthung' ? 'luk-thung' : t[c]) !== key)
      if (!others.length) continue
      const odd = pick(others, rnd)
      const all = shuffle([...same, odd], rnd)
      const choices = all.map((t: any) => t.title)
      if (new Set(choices).size < 4) continue // identical titles could not be told apart
      out.push({
        id: 'odd-' + odd.id + out.length,
        stage: { prompt: 'เพลงไหนไม่เข้าพวก', note: 'ดูจากปกและชื่อเพลง แล้วคิดว่าอะไรที่เหมือนกัน' },
        input: { type: 'choice', choices, covers: all.map((t: any) => t.cover ?? '') },
        answers: [odd.title],
        reveal: { answer: songAnswer(odd), image: odd.cover, note: 'อีกสามเพลงเหมือนกันที่' + label[c] + ': ' + (c === 'genre' ? GENRE_TH[key] ?? key : key) },
        hints: [H('สังเกตที่' + label[c]), { eliminate: true, text: 'ตัดตัวเลือกที่เข้าพวกออก 1 ข้อ' }],
      })
    }
    return out
  },
}

const musicMv: GameDef = {
  id: 'music-mv', category: 'music', title: 'ทาย MV', tagline: 'ดูคลิป MV แบบปิดเสียง ทายชื่อเพลง', icon: 'clapperboard',
  status: 'live', timer: 40, input: 'search',
  how: 'ดูคลิปสั้น 12 วินาทีจาก MV ทางการแบบปิดเสียง แล้วพิมพ์ทายชื่อเพลง ดูซ้ำได้ไม่จำกัด',
  filters: musicFilters(),
  load: async () => {
    const [all, mvs] = await Promise.all([pack('music'), pack('mv').catch(() => [])])
    const byId = new Map<string, any>((mvs as any[]).map(m => [m.id, m]))
    const pool = openMusic(all)
      .filter((t: any) => byId.has(t.id))
      .map((t: any) => ({ ...t, mv: byId.get(t.id) }))
    return { pool, ctx: { options: trackOptions(all) } }
  },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(t => {
    const pct = 0.15 + rnd() * 0.70
    const dur = 12
    const total = typeof t.mv.dur === 'number' && t.mv.dur > dur ? t.mv.dur : 0
    const start = total ? Math.round(Math.min(total - dur, total * pct)) : 0
    return {
      id: t.id,
      stage: {
        prompt: 'MV นี้คือเพลงอะไร',
        video: { yt: t.mv.yt, start, dur, ...(total ? {} : { startPct: pct }), muted: true, maskBottom: true },
        note: 'คลิป MV 12 วินาที',
      },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง' },
      answers: [t.id],
      reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year + ' · ' + (GENRE_TH[t.genre] ?? t.genre) },
      hints: [H('ยุค ' + t.era + ' · แนว ' + (GENRE_TH[t.genre] ?? t.genre)), { text: 'เปิดเสียงคลิป MV', unmute: true }],
    }
  }),
}

const kpopDance: GameDef = {
  id: 'kpop-dance', category: 'music', title: 'ทายท่าเต้น K-Pop', tagline: 'ดูคลิปท่าเต้นแบบปิดเสียง ทายชื่อเพลง', icon: 'person-standing',
  status: 'live', timer: 40, input: 'search',
  how: 'ดูคลิปท่าเต้นแบบปิดเสียงและเบลอภาพ 12 วินาที แล้วทายว่าเป็นเพลง K-pop เพลงอะไร',
  filters: musicFilters().filter(f => f.key !== 'genre'),
  load: async () => {
    const [all, dances] = await Promise.all([pack('music'), pack('dance').catch(() => [])])
    const kpop = all.filter((t: any) => t.genre === 'k-pop')
    const byId = new Map<string, any>((dances as any[]).map(d => [d.id, d]))
    const pool = kpop
      .filter((t: any) => byId.has(t.id))
      .map((t: any) => ({ ...t, dance: byId.get(t.id) }))
    return { pool, ctx: { options: trackOptions(kpop) } }
  },
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(t => {
    const pct = 0.25 + rnd() * 0.50
    const dur = 12
    const total = typeof t.dance.dur === 'number' && t.dance.dur > dur ? t.dance.dur : 0
    const start = total ? Math.round(Math.min(total - dur, total * pct)) : 0
    return {
      id: t.id,
      stage: {
        prompt: 'ท่าเต้นนี้คือเพลงอะไร',
        video: {
          yt: t.dance.yt,
          start,
          dur,
          ...(total ? {} : { startPct: pct }),
          muted: true,
          filter: 'grayscale(1) contrast(1.4) blur(2px)',
        },
        note: 'คลิปท่าเต้น 12 วินาที',
      },
      input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อเพลง K-Pop' },
      answers: [t.id],
      reveal: { answer: songAnswer(t), image: t.cover, note: 'ปี ' + t.year },
      hints: [{ text: 'เอาเบลอออก', unblur: true }, H('ศิลปิน: ' + t.artist)],
    }
  }),
}

// ---------- logo ----------
const logoOptions = (all: any[]): Option[] => all.map(l => ({ value: l.id, label: l.brand, sub: l.cat }))
const loadLogo = (base?: (l: any) => boolean) => async () => {
  const all = await pack('logos')
  return { pool: base ? all.filter(base) : all, ctx: { options: logoOptions(all), all } }
}
// brands whose logo file shows no brand name as text (checked by eye on a contact sheet of all 162 logos)
const SYMBOL_ONLY = ['apple', 'instagram', 'spotify', 'tiktok', 'twitterx', 'telegram', 'pinterest', 'linkedin', 'whatsapp', 'playstation', 'xbox', 'mcdonalds', 'nike', 'mitsubishi', 'mercedesbenz', 'audi']

const fullLogo: GameDef = {
  id: 'logo-full', category: 'logo', title: 'Full Logo', tagline: 'โลโก้สัญลักษณ์ล้วน ทายแบรนด์', icon: 'badge',
  status: 'live', timer: 20, input: 'search', how: 'ดูโลโก้ที่ไม่มีตัวอักษรชื่อแบรนด์ แล้วทายว่าเป็นแบรนด์อะไร (ตอนนี้ใช้เฉพาะแบรนด์ที่เป็นสัญลักษณ์ล้วนที่คัดไว้)',
  load: loadLogo((l: any) => !!l.url && SYMBOL_ONLY.includes(norm(l.brand))),
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(l => ({
    id: l.id,
    stage: { prompt: 'โลโก้นี้ของแบรนด์อะไร', image: l.url, imageClass: 'logo' },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อแบรนด์' },
    answers: [l.id], reveal: { answer: l.brand, note: l.cat },
    hints: [H('หมวดธุรกิจ: ' + l.cat), H('ขึ้นต้นด้วย "' + first(l.brand) + '" มี ' + l.brand.length + ' ตัวอักษร')],
  })),
}

const logoSnippet: GameDef = {
  id: 'logo-snippet', category: 'logo', title: 'Logo Snippet', tagline: 'ซูมเจาะจุดโลโก้', icon: 'zoom-in',
  status: 'live', timer: 25, input: 'search', how: 'ดูโลโก้ที่ซูมเข้าเฉพาะจุด แล้วทายแบรนด์',
  load: loadLogo((l: any) => !!l.url),
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(l => ({
    id: l.id,
    stage: { prompt: 'โลโก้ที่ซูมใกล้นี้ของแบรนด์อะไร', image: l.url, imageClass: 'logo', zoom: { level: l.zoom.zoom_level, x: l.zoom.focus_x, y: l.zoom.focus_y } },
    input: { type: 'search', options: ctx.options, placeholder: 'พิมพ์ชื่อแบรนด์' },
    answers: [l.id], reveal: { answer: l.brand, note: l.cat },
    hints: [H('หมวดธุรกิจ: ' + l.cat), { text: 'ซูมถอยออกให้เห็นกว้างขึ้น', zoomOut: true }],
  })),
}

const rgbOf = (hex: string): [number, number, number] => { const m = hex.replace('#', ''); return [parseInt(m.slice(0, 2), 16), parseInt(m.slice(2, 4), 16), parseInt(m.slice(4, 6), 16)] }
const rgbDist = (a: string, b: string) => { const x = rgbOf(a), y = rgbOf(b); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]) }
const isNeutral = (hex: string) => { const [r, g, b] = rgbOf(hex); const mx = Math.max(r, g, b); return mx - Math.min(r, g, b) <= 15 || (mx > 0 && (mx - Math.min(r, g, b)) / mx < 0.1) }

function rgbToLab(hex: string): [number, number, number] {
  const lin = (v: number) => {
    const x = v / 255
    return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4
  }
  const [r, g, b] = rgbOf(hex).map(lin)
  const x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
  const y = r * 0.2126729 + g * 0.7151522 + b * 0.072175
  const z = (r * 0.0193339 + g * 0.119192 + b * 0.9503041) / 1.08883
  const f = (t: number) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116)
  const fx = f(x), fy = f(y), fz = f(z)
  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)]
}
const labDist = (a: string, b: string) => { const x = rgbToLab(a), y = rgbToLab(b); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]) }

// Similar-shade decoys in the same color family: close enough to be challenging,
// perceptually distinct enough to tell apart (ΔE >= 15), and well clear of every other colour in the brand's palette.
function decoyColors(avoid: string[], like: string, rnd: () => number) {
  const [h, s, l] = hexToHsl(like)
  const others = avoid.filter(a => a !== like)
  const yellow = h >= 40 && h <= 70
  const minS = Math.min(s, Math.max(28, s * 0.55))
  const minL = yellow ? Math.min(l, 36) : 15
  const out: string[] = []
  const tiers = [
    { dh: yellow ? 15 : 22, ds: 28, dl: 22, minLike: 15, maxLike: 32, minOther: 24, minOut: 15 },
    { dh: yellow ? 24 : 34, ds: 38, dl: 30, minLike: 13, maxLike: 42, minOther: 20, minOut: 13 },
    { dh: 55, ds: 48, dl: 36, minLike: 12, maxLike: 56, minOther: 16, minOut: 12 },
  ]
  for (const t of tiers) {
    let guard = 0
    while (out.length < 3 && guard++ < 300) {
      const ch = ((h + (rnd() * 2 - 1) * t.dh) % 360 + 360) % 360
      const cs = Math.max(minS, Math.min(98, s + (rnd() * 2 - 1) * t.ds))
      const cl = Math.max(minL, Math.min(84, l + (rnd() * 2 - 1) * t.dl))
      const c = hslToHex(ch, cs, cl)
      if (isNeutral(c)) continue
      const dLike = labDist(like, c)
      if (dLike < t.minLike || dLike > t.maxLike || rgbDist(like, c) < 22) continue
      if (others.some(a => labDist(a, c) < t.minOther)) continue
      if (out.some(o => labDist(o, c) < t.minOut || rgbDist(o, c) < 22)) continue
      out.push(c)
    }
    if (out.length === 3) break
  }
  return out
}

const colorMaster: GameDef = {
  id: 'color-master', category: 'logo', title: 'Color Master', tagline: 'ตาเทพแยกสีแบรนด์', icon: 'palette',
  status: 'live', timer: 20, input: 'choice', how: 'โลโก้ของแบรนด์มักมีหลายสี ดูเงาโลโก้และชื่อแบรนด์ แล้วเลือกสีที่เป็นหนึ่งในสีประจำแบรนด์ (ในโลโก้มีให้เลือกแค่สีเดียว ส่วนอีก 3 ตัวเลือกเป็นสีที่แบรนด์ไม่ได้ใช้)',
  load: loadLogo((l: any) => l.colorOk && l.palette.some((c: string) => !isNeutral(c))),
  build: (pool, ctx, n, rnd) => take(pool, n, rnd).map(l => {
    const brandCols: string[] = l.palette.map((c: string) => c.toUpperCase())
    const chromatic = brandCols.filter(c => !isNeutral(c))
    const vivid = chromatic.filter(c => Math.max(...rgbOf(c)) > 50)
    const main = pick(vivid.length ? vivid : chromatic, rnd)
    const choices = shuffle([main, ...decoyColors(brandCols, main, rnd)], rnd)
    return {
      id: l.id,
      stage: { prompt: 'สีไหนเป็นสีประจำของแบรนด์นี้', text: l.brand, image: l.url, imageClass: 'logo', silhouette: true },
      input: { type: 'choice', choices, swatch: true },
      answers: [main], reveal: { answer: l.brand + ' ' + main, note: 'สีประจำแบรนด์: ' + brandCols.join(', '), image: l.url },
      hints: [{ eliminate: true, text: 'ตัดตัวเลือกที่ผิดออก 1 สี' }, { eliminate: true, text: 'ตัดตัวเลือกที่ผิดออกอีก 1 สี' }],
    } as Question
  }),
}

// ---------- word games ----------
const wordFilters = (): FilterDef[] => [tierFilter()]
const loadWords = async () => ({ pool: await pack('words'), ctx: {} })

const hangman: GameDef = {
  id: 'hangman', category: 'word', title: 'Classic Hangman', tagline: 'เดาตัวอักษรก่อนครบ 6 ครั้ง', icon: 'type',
  status: 'live', timer: 60, input: 'hangman', how: 'แตะตัวอักษร A–Z เพื่อเปิดช่องว่างของคำ ผิดได้ไม่เกิน 6 ครั้ง',
  filters: wordFilters(), load: loadWords,
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(w => {
    const letters = Array.from(new Set(w.word.split('')))
    return {
      id: w.word,
      stage: { prompt: 'หมวดคำ: ' + w.cat, sub: w.word.length + ' ตัวอักษร' },
      input: { type: 'hangman', word: w.word },
      answers: [w.word], reveal: { answer: w.word, note: w.th },
      hints: [H(w.hintTh), H('คำนี้มีตัวอักษร ' + pick(letters, rnd))],
    } as Question
  }),
}

const spellingBee: GameDef = {
  id: 'spelling-bee', category: 'word', title: 'Spelling Bee', tagline: 'ฟังเสียง แล้วสะกดคำ', icon: 'volume',
  status: 'live', timer: 40, input: 'typing', how: 'กดฟังเสียงอ่านคำศัพท์ แล้วพิมพ์ตัวสะกดให้ถูกทุกตัว',
  filters: wordFilters(), load: loadWords,
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(w => ({
    id: w.word,
    stage: { prompt: 'ฟังแล้วพิมพ์คำที่ได้ยิน', tts: { text: w.word.toLowerCase(), lang: 'en-US', rate: 0.8 } },
    input: { type: 'typing', length: w.word.length, placeholder: 'พิมพ์คำศัพท์' },
    answers: [w.word], reveal: { answer: w.word, note: w.th },
    hints: [H(w.hintEn + ' (' + w.word.length + ' ตัวอักษร)'), H('แปลว่า ' + w.th + ' ขึ้นต้นด้วย ' + w.word[0])],
  })),
}

const anagram: GameDef = {
  id: 'anagram', category: 'word', title: 'Anagram Scramble', tagline: 'เรียงตัวอักษรให้เป็นคำ', icon: 'shuffle',
  status: 'live', timer: 40, input: 'drag', how: 'แตะตัวอักษรที่สลับกัน เรียงให้เป็นคำศัพท์ตามความหมายภาษาไทย',
  filters: wordFilters(), load: loadWords,
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(w => {
    let letters = shuffle(w.word.split(''), rnd)
    let guard = 0
    while (letters.join('') === w.word && guard++ < 10) letters = shuffle(letters, rnd)
    return {
      id: w.word,
      stage: { prompt: 'เรียงตัวอักษรให้เป็นคำที่แปลว่า', text: w.th, sub: w.hintTh },
      input: { type: 'letters', letters, length: w.word.length },
      answers: [w.word], reveal: { answer: w.word, note: w.hintEn },
      hints: [H('ขึ้นต้นด้วยตัว ' + w.word[0]), H('ขึ้นต้นด้วยตัว ' + w.word[0] + ' และลงท้ายด้วยตัว ' + w.word[w.word.length - 1])],
    } as Question
  }),
}

// ---------- english skills ----------
const loadEnglish = (mode: string) => async () => {
  const all = await pack('english')
  return { pool: all.filter((q: any) => q.mode === mode), ctx: {} }
}
const noteOf = (q: any) => q.why

function choiceGame(id: string, title: string, tagline: string, icon: string, mode: string, how: string, timer = 25): GameDef {
  return {
    id, category: 'skill', title, tagline, icon, status: 'live', timer, input: 'choice', how,
    filters: [tierFilter()], load: loadEnglish(mode),
    build: (pool, _c, n, rnd) => take(pool, n, rnd).map(q => {
      const { prompt, text } = splitPrompt(q.q)
      return {
        id: q.id, stage: { prompt, text },
        input: { type: 'choice', choices: shuffle(q.choices ?? [], rnd) },
        answers: [q.a], reveal: { answer: q.a, note: noteOf(q) },
        hints: [{ eliminate: true, text: 'ตัดตัวเลือกที่ผิดออก 1 ข้อ' }, { eliminate: true, text: 'ตัดตัวเลือกที่ผิดออกอีก 1 ข้อ' }],
      } as Question
    }),
  }
}

const visualVocab: GameDef = {
  id: 'visual-vocab', category: 'skill', title: 'Visual Vocab', tagline: 'ดูภาพ พิมพ์คำศัพท์', icon: 'image',
  status: 'live', timer: 35, input: 'typing', how: 'ดูรูปและโจทย์ภาษาอังกฤษ แล้วพิมพ์คำศัพท์ที่ถูกต้อง',
  filters: [tierFilter()], load: loadEnglish('visual_vocab'),
  build: (pool, _c, n, rnd) => take(pool.filter((q: any) => q.img), n, rnd).map(q => ({
    id: q.id, stage: { prompt: q.q, image: q.img, imageClass: 'photo' },
    input: { type: 'typing', length: q.a.length, placeholder: 'พิมพ์คำศัพท์' },
    answers: [q.a], reveal: { answer: q.a, note: noteOf(q) },
    hints: [{ reveal: 'first', text: 'ตัวอักษรแรกและจำนวนตัวอักษร' }, { toChoices: q.choices ?? [], text: 'เปลี่ยนเป็น 4 ตัวเลือก' }],
  })),
}

const echo: GameDef = {
  id: 'echo-dictation', category: 'skill', title: 'Echo Dictation', tagline: 'ฟังแล้วพิมพ์ตามที่ได้ยิน', icon: 'headphones',
  status: 'live', timer: 40, input: 'typing', how: 'ฟังเสียงอ่านคำศัพท์ แล้วพิมพ์สะกดให้ถูกทุกตัว',
  filters: [tierFilter()], load: loadEnglish('echo_dictation'),
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(q => ({
    id: q.id, stage: { prompt: 'ฟังเสียงแล้วพิมพ์คำที่ได้ยิน', tts: { text: q.a, lang: 'en-US', rate: 0.8 } },
    input: { type: 'typing', length: q.a.length, placeholder: 'พิมพ์คำศัพท์' },
    answers: [q.a], reveal: { answer: q.a, note: noteOf(q) },
    hints: [H(q.q), { reveal: 'edges', text: 'ตัวอักษรแรกและตัวสุดท้าย' }],
  })),
}

const audioScramble: GameDef = {
  id: 'audio-scramble', category: 'skill', title: 'Audio Scramble', tagline: 'ฟังประโยค เรียงบล็อกคำ', icon: 'blocks',
  status: 'live', timer: 50, input: 'drag', how: 'ฟังประโยคแล้วแตะเรียงบล็อกคำที่สลับกันให้เป็นประโยคที่ถูกต้อง',
  filters: [tierFilter()], load: loadEnglish('audio_scramble'),
  build: (pool, _c, n, rnd) => take(pool, n, rnd).filter(q => /\[(.*)\]/.test(q.q)).map(q => {
    const blocks = (q.q.match(/\[(.*)\]/) as RegExpMatchArray)[1].split(' / ').map((s: string) => s.trim())
    const words = q.a.split(' ')
    return {
      id: q.id, stage: { prompt: 'ฟังประโยค แล้วเรียงบล็อกให้ถูกต้อง', tts: { text: q.a, lang: 'en-US', rate: 0.85 } },
      input: { type: 'order', blocks: shuffle(blocks, rnd) },
      answers: [q.a], reveal: { answer: q.a, note: noteOf(q) },
      hints: [H('คำแรกคือ "' + words[0] + '" คำสุดท้ายคือ "' + words[words.length - 1] + '"'), H('ครึ่งประโยคแรก: ' + words.slice(0, Math.ceil(words.length / 2)).join(' ') + ' ...')],
    } as Question
  }),
}

const fillSound: GameDef = {
  id: 'fill-sound', category: 'skill', title: 'Fill in the Sound', tagline: 'ฟังบทสนทนา เติมคำที่หายไป', icon: 'messages',
  status: 'live', timer: 45, input: 'typing', how: 'ฟังบทสนทนาสั้นๆ แล้วพิมพ์คำที่หายไปในซับไตเติล',
  filters: [tierFilter()], load: loadEnglish('fill_in_the_sound'),
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(q => {
    const { prompt, text } = splitPrompt(q.q)
    const body = text ?? q.q
    const spoken = body.replace(/_{3,}/, q.a).replace(/^[A-Za-z ]+:\s*/gm, '').replace(/['‘’“”"]/g, (m: string) => (m === "'" || m === '"' ? '' : m)).replace(/\n/g, ' ')
    return {
      id: q.id, stage: { prompt: 'ฟังบทสนทนา แล้วเติมคำที่หายไป', text: body, tts: { text: spoken, lang: 'en-US', rate: 0.9 } },
      input: { type: 'typing', length: q.a.length, placeholder: 'พิมพ์คำที่หายไป' },
      answers: [q.a], reveal: { answer: q.a, note: noteOf(q) },
      hints: [{ reveal: 'first', text: 'ตัวอักษรแรกและจำนวนตัวอักษร' }, { toChoices: q.choices ?? [], text: 'เปลี่ยนเป็น 4 ตัวเลือก' }],
    } as Question
  }),
}

// ---------- phonetic ----------
const phonetic: GameDef = {
  id: 'phonetic-decoder', category: 'other', title: 'Phonetic Decoder', tagline: 'ฟังคำต่างชาติ ถอดเป็นตัวอักษร', icon: 'languages',
  status: 'live', timer: 60, input: 'typing', how: 'ฟังเสียงคำศัพท์ภาษาต่างประเทศ แล้วพิมพ์คำอ่านเป็นตัวอักษรอังกฤษ (a–z) ทายได้ 5 ครั้ง ทุกครั้งตัวอักษรที่ถูกตำแหน่งจะเปิดค้างไว้ ทายไม่ครบคำก็ได้คะแนนตามจำนวนตัวอักษรที่ถูกตำแหน่ง',
  filters: [{
    key: 'region', label: 'ภูมิภาค',
    options: ['Asia East & Southeast', 'South Asia & Middle East', 'Europe West & North', 'Europe East & South', 'Americas, Africa & Oceania'].map(v => ({ value: v, label: v })),
    test: (x, v) => x.region === v,
  }],
  load: async () => ({ pool: await pack('phonetic'), ctx: {} }),
  build: (pool, _c, n, rnd) => take(pool, n, rnd).map(p => ({
    id: p.id,
    stage: { prompt: 'ฟังแล้วพิมพ์คำอ่านเป็นอักษรอังกฤษ', audio: { src: p.audio }, tts: { text: p.text, lang: p.code }, sub: p.pattern },
    input: { type: 'typing', length: p.a.length, placeholder: 'พิมพ์คำอ่าน เช่น itadakimasu' },
    answers: [p.a], attempts: 5, spell: true,
    reveal: { answer: p.a + ' (' + p.text + ')', note: p.th + ' · อ่านว่า ' + p.say + ' · ' + p.fact },
    hints: [H(p.country + ' · ' + p.lang + ' · แปลว่า ' + p.th), { reveal: 'edges', text: 'ตัวอักษรแรกและตัวสุดท้าย' }],
  })),
}

// ---------- not yet playable ----------
const soon = (id: string, category: Category, title: string, tagline: string, icon: string, input: GameDef['input'], reason: string): GameDef => ({
  id, category, title, tagline, icon, status: 'soon', soonReason: reason, timer: 30, input, how: tagline,
})

/* Categories switched off for now: hidden from menus, and their games cannot be opened or played. Remove from this list to reopen. */
export const CLOSED: Category[] = []
export const OPEN_CATS = (Object.keys(CATS) as Category[]).filter(k => !CLOSED.includes(k))

const ALL_GAMES: GameDef[] = [
  flagMaster, hintDistance, landmark,
  borderChain, targetRadar,
  nextStation,
  landmarkStation, metroConnect,
  musicNormal, stepUp, distorted, reverseSong,
  musicWordle,
  deadpan,
  crossTranslate, oddOne,
  mashup,
  musicMv, kpopDance,
  fullLogo, logoSnippet, colorMaster,
  pictureReveal,
  hangman, spellingBee, anagram,
  visualVocab,
  choiceGame('translate-rush', 'Translate Rush', 'จับคู่คำและประโยคไทย–อังกฤษ', 'languages', 'translate_rush', 'เลือกคำแปลหรือประโยคที่ตรงความหมายที่สุดจาก 4 ตัวเลือก', 20),
  choiceGame('synonym-strike', 'Synonym Strike', 'คำที่ความหมายเหมือนหรือตรงข้าม', 'equal', 'synonym_strike', 'เลือกคำที่มีความหมายเหมือนหรือตรงข้ามตามบริบทของประโยค', 20),
  choiceGame('grammar-matrix', 'Grammar Matrix', 'เติมคำให้ถูกไวยากรณ์', 'braces', 'grammar_fill', 'เลือกคำหรือรูปที่เติมช่องว่างได้ถูกต้องตามหลักไวยากรณ์', 30),
  choiceGame('error-hunter', 'Error Hunter', 'หาจุดที่ผิดแกรมม่า', 'search', 'error_hunter', 'อ่านประโยคแล้วเลือกส่วนที่ผิดไวยากรณ์', 35),
  echo, audioScramble, fillSound,
  phonetic,
  { id: 'sudoku', category: 'other', title: 'Sudoku', tagline: 'เติมเลขให้ครบ มีโจทย์ใหม่ทุกวัน', icon: 'grid', status: 'live', timer: 0, input: 'choice', how: 'เติมเลขให้ทุกแถว คอลัมน์ และกล่องไม่ซ้ำกัน', href: '/sudoku' },
]

export const GAMES: GameDef[] = ALL_GAMES.filter(g => !CLOSED.includes(g.category))
export const gameById = (id: string) => GAMES.find(g => g.id === id)
export const gamesIn = (c: Category) => GAMES.filter(g => g.category === c)
