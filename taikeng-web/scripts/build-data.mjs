import fs from 'node:fs'
import path from 'node:path'
const src = path.resolve('../data')
const out = path.resolve('public/data')
fs.mkdirSync(out, { recursive: true })
const dead = fs.existsSync('scripts/dead-links.json') ? JSON.parse(fs.readFileSync('scripts/dead-links.json', 'utf8')) : []
const isDead = (pack, id, field) => dead.some(d => d.pack === pack && d.id === id && d.field === field)
const final = fs.existsSync('scripts/image-final.json') ? JSON.parse(fs.readFileSync('scripts/image-final.json', 'utf8')) : { pictures: {}, landmarks: {} }
const r = (f) => JSON.parse(fs.readFileSync(path.join(src, f + '_MasterData.json'), 'utf8'))
const w = (n, d) => fs.writeFileSync(path.join(out, n + '.json'), JSON.stringify(d))

const geo = r('Geography')
w('countries', geo.filter(x => x.type === 'country' && x.media_urls?.flag).map(x => ({
  id: x.code, th: x.name_th, en: x.name_en, region: x.region, flag: x.media_urls.flag,
  capital: x.hints?.capital_th ?? null, clue: x.hints?.clue ?? null, lat: x.latitude, lon: x.longitude, adj: x.adjacent_to ?? [],
})))
w('landmarks', geo.filter(x => x.type === 'world_landmark' && x.media_urls?.photo).map(x => ({
  id: x.code, th: x.name_th, en: x.name_en, region: x.region, photo: x.media_urls.photo,
  country: x.hints?.country ?? null, continent: x.hints?.continent ?? null, lat: x.latitude, lon: x.longitude,
})))
// photos come from scripts/fetch-thai-landmarks.mjs (the master-data links are mostly dead); places without a working photo are left out
const thImg = fs.existsSync('scripts/thai-landmark-images.json') ? JSON.parse(fs.readFileSync('scripts/thai-landmark-images.json', 'utf8')) : {}
w('thai-landmarks', geo.filter(x => x.type === 'thai_landmark' && thImg[x.code]).map(x => ({
  id: x.code, th: x.name_th, en: x.name_en, region: x.region, photo: thImg[x.code], clue: x.hints?.clue ?? null,
  lat: x.latitude, lon: x.longitude,
})))
// The full official motto with only the province's own name (and its short forms) blanked out.
// The master data's masked_slogan also hides famous places (เกาะช้าง, พระพุทธชินราช...), which are the clues the game is about.
// Hand-picked forms: an automatic stem match would also blank landmarks such as พระธาตุพนม.
const NAME_FORMS = {
  'กรุงเทพมหานคร': ['กรุงเทพฯ'], 'นนทบุรี': ['นนท์'], 'พระนครศรีอยุธยา': ['ศรีอยุธยา'], 'จันทบุรี': ['จันทบุรี', 'จันทบูร'],
  'นครราชสีมา': ['โคราช'], 'อุบลราชธานี': ['อุบล'], 'กาญจนบุรี': ['กาญจน์'],
}
const BLANK = '[_____]'
const slogan = x => {
  const full = x.hints?.motto_full
  if (!full) return x.hints?.masked_slogan ?? null
  const forms = [x.name_th, ...(NAME_FORMS[x.name_th] ?? [])].sort((a, b) => b.length - a.length)
  return forms.reduce((s, f) => s.split(f).join(BLANK), full)
}
w('provinces', geo.filter(x => x.type === 'province').map(x => ({
  id: x.code, th: x.name_th, en: x.name_en, region: x.region, lat: x.latitude, lon: x.longitude,
  slogan: slogan(x), adj: x.adjacent_to ?? [],
})))

const tr = r('Transit')
w('stations', tr.map(x => ({
  id: x.station_id, th: x.station_name_th, en: x.station_name_en, line: x.line_name, color: x.line_color_hex,
  seq: x.sequence_order, prev: x.prev_station, next: x.next_station, ix: x.interchanges ?? [],
  lat: x.latitude, lon: x.longitude,
})))
w('station-landmarks', tr.flatMap(s => (s.nearby_landmarks ?? []).map((l, i) => ({
  id: s.station_id + '_' + i, station: s.station_name_th, line: s.line_name, color: s.line_color_hex, name: l.landmark_name, type: l.landmark_type,
  dist: l.distance_m, img: l.image_url, clue: l.clue_hint,
}))).map(l => (final.landmarks[l.id] ? { ...l, img: final.landmarks[l.id] } : isDead('station-landmarks', l.id, 'img') ? { ...l, img: null } : l)))

const mu = r('Music').filter(x => /^https?:/.test(x.audio_preview_url || '') && !isDead('music', x.track_id, 'audio'))
w('music', mu.map(x => ({
  id: x.track_id, artist: x.artist, title: x.title, year: x.release_year, genre: x.genre, era: x.era_tag,
  audio: x.audio_preview_url, cover: x.cover_image_url, lang: x.language, kind: x.artist_type, vocal: x.vocal_gender, fame: x.fame_tier,
  hook: x.is_verified ? x.lyrics_hook : null, tr: x.translated_lyrics || null,
})))

w('pictures', r('Picture').map(x => ({
  id: x.image_id, cat: x.category, a: x.answer_name, aliases: x.accept_aliases.split(',').map(s => s.trim()).filter(Boolean),
  img: final.pictures[x.image_id] ?? (x.is_playable && !isDead('pictures', x.image_id, 'img') ? x.image_url : null), hint: x.hint,
})).filter(x => x.img))

w('logos', r('Logo').map(x => ({
  id: x.id, brand: x.brand_name, cat: x.category, url: isDead('logos', x.id, 'url') ? null : x.logo_url,
  palette: x.color_palette.split(',').map(s => s.trim()), colorOk: !!x.is_color_playable, zoom: x.zoom_config,
})))

w('words', r('WordGame').map(x => ({
  word: x.word, cat: x.category, th: x.translation_th, hintEn: x.hint_en, hintTh: x.hint_th, tier: x.difficulty_tier,
})))

const tier = { Basic: 'Easy', Intermediate: 'Medium', Advanced: 'Hard' }
w('english', r('English').map(x => ({
  id: x.question_id, mode: x.game_mode, tier: tier[x.difficulty_level] ?? 'Medium', q: x.question_text,
  img: x.image_url, a: x.correct_answer, choices: x.choices && x.choices !== 'NULL' ? x.choices.split(' | ') : null,
  why: x.explanation_th,
})))

w('phonetic', r('Phonetic_Decoder').map(x => ({
  id: x.id, region: x.region, country: x.country, lang: x.language, code: x.lang_code, text: x.original_text,
  a: x.romanized_answer, pattern: x.hangman_pattern, th: x.meaning_th, say: x.pronunciation_guide_th,
  fact: x.fun_fact_context, audio: x.audio_url,
})))

for (const f of fs.readdirSync(out)) console.log(f, (fs.statSync(path.join(out, f)).size / 1024).toFixed(0) + 'KB')
