// Reads curated YouTube IDs from ../data/mv_ids.csv (columns: song_id, yt),
// verifies each ID via YouTube oEmbed (no API key required), validates title rules,
// caches responses in scripts/mv-cache.json, and writes public/data/mv.json (or dance.json with --dance).
import fs from 'node:fs'
import path from 'node:path'

const args = process.argv.slice(2)
const isDance = args.includes('--dance')
const refresh = args.includes('--refresh')
const csvFlagIdx = args.indexOf('--csv')
const customCsv = csvFlagIdx >= 0 ? args[csvFlagIdx + 1] : null

const musicPath = path.resolve('public/data/music.json')
const cachePath = path.resolve('scripts/mv-cache.json')
const outPath = path.resolve(isDance ? 'public/data/dance.json' : 'public/data/mv.json')
const reportPath = path.resolve(isDance ? 'scripts/dance-report.txt' : 'scripts/mv-report.txt')

const defaultCsvCandidates = isDance
  ? [path.resolve('../data/dance_ids.csv'), path.resolve('../data/mv_ids.csv'), path.resolve('data/dance_ids.csv'), path.resolve('data/mv_ids.csv')]
  : [path.resolve('../data/mv_ids.csv'), path.resolve('data/mv_ids.csv')]
const csvPath = customCsv
  ? path.resolve(customCsv)
  : defaultCsvCandidates.find(p => fs.existsSync(p)) ?? path.resolve('../data/mv_ids.csv')

const MV_INCLUDE = /official\s*m\/?v|official\s*music\s*video|m\/v|\bmv\b|【mv】/i // SM titles say just 'Title' MV
const MV_EXCLUDE = /\b(lyric|lyrics|cover|reaction|live|teaser|audio|karaoke)\b|dance\s*practice/i

// Official channels often title a real MV "Official Video", "Music Video" or just the song name. Those pass only when the
// channel looks official, the title names the song, and nothing says it is a lyric / audio / visualizer / live upload.
const MV_NOT_VIDEO = /\b(lyric|lyrics|audio|visuali[sz]er|live|session|concert|teaser|trailer|shorts?|karaoke|cover|reaction|remix|instrumental|sped\s*up|slowed|topic|playlist|full\s*album)\b|dance\s*practice|เนื้อเพลง|คาราโอเกะ/i

// Dance: a stage from a TV music show is one song with the real choreography, useful for B-sides without a practice video
const STAGE_RE = /\bstage\b|comeback|music\s*bank|inkigayo|m\s*countdown|music\s*core|the\s*show|show\s*champion|special\s*stage|뮤직뱅크|인기가요|엠카운트다운|음악중심/i
const MUSIC_SHOW_CHANNELS = ['kbs kpop', 'kbs world tv', 'mnet k pop', 'mnet kpop', 'm2', 'mbckpop', 'sbs kpop', 'the k pop', 'theshow', 'show champion', 'studio choom']
const isMusicShowChannel = ch => { const c = normText(ch); return MUSIC_SHOW_CHANNELS.some(x => c === x || c.startsWith(x + ' ') || c.includes(x)) }

const DANCE_INCLUDE = /dance\s*practice|choreography\s*video|dance\s*video|안무\s*영상|performance\s*video|dance\s*cover|cover\s*dance|kpop\s*in\s*public|mirrored|mirror|dance|안무|choreography|performance/i
const DANCE_EXCLUDE = /\b(random|medley|mashup|compilation|megamix|mix|songs|vs\.?|tutorial|slow|breakdown|explanation|reaction|kids|lyrics)\b/i

const KNOWN_LABELS = [
  'hybe', 'smtown', 'jyp', 'yg', '1thek', 'studio choom', 'mnet', 'genierock', 'gmm', 'grammy',
  'whattheduck', 'boxx music', 'smallroom', 'loveis', 'wayfer', 'yupp', 'spicydisc', 'muzik move',
  'rsiam', 'rs official', 'vevo', 'warner', 'sony', 'universal', 'atlantic', 'republic', 'columbia',
  'starship', 'cube', 'kq', 'pledise', 'pledis', 'rbw', 'ist', 'wakeone', 'ador', 'source music',
  'bighit', 'fantagio', 'fnc', 'woollim', 'wm entertainment', 'dsp', 'top media', 'modhaus',
  'theblacklabel', 'blackpink', 'bts', 'twice', 'stray kids', 'newjeans', 'ive', 'aespa', 'seventeen',
]

function normText(s) {
  return String(s || '')
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim()
}

function extractYtId(raw) {
  const s = String(raw || '').trim()
  if (!s) return ''
  if (/^[A-Za-z0-9_-]{11}$/.test(s)) return s
  try {
    const u = new URL(s)
    if (u.hostname.includes('youtu.be')) {
      const id = u.pathname.replace(/^\//, '').split('/')[0]
      if (/^[A-Za-z0-9_-]{11}$/.test(id)) return id
    }
    const v = u.searchParams.get('v')
    if (v && /^[A-Za-z0-9_-]{11}$/.test(v)) return v
    const m = u.pathname.match(/\/(?:embed|shorts|v)\/([A-Za-z0-9_-]{11})/)
    if (m) return m[1]
  } catch {}
  return ''
}

function parseCsvLine(line) {
  const out = []
  let cur = ''
  let q = false
  for (let i = 0; i < line.length; i++) {
    const ch = line[i]
    if (q) {
      if (ch === '"' && line[i + 1] === '"') { cur += '"'; i++ }
      else if (ch === '"') q = false
      else cur += ch
    } else if (ch === '"') {
      q = true
    } else if (ch === ',') {
      out.push(cur.trim())
      cur = ''
    } else {
      cur += ch
    }
  }
  out.push(cur.trim())
  return out
}

function readCsv(file) {
  const raw = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '')
  const lines = raw.split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith('#'))
  if (!lines.length) return []
  const header = parseCsvLine(lines[0]).map(h => h.toLowerCase())
  const idIdx = header.findIndex(h => h === 'song_id' || h === 'id' || h === 'track_id')
  const ytIdx = header.findIndex(h => h === 'yt' || h === 'youtube_id' || h === 'video_id' || h === 'url')
  const typeIdx = header.findIndex(h => h === 'type' || h === 'mode' || h === 'kind')
  // optional: a person checked this clip by eye (e.g. the title is in Korean); the keyword and title checks are skipped
  const okIdx = header.findIndex(h => h === 'ok' || h === 'approved')
  if (idIdx < 0 || ytIdx < 0) {
    throw new Error(`CSV header must include "song_id" and "yt" (found: ${header.join(', ')})`)
  }
  const rows = []
  for (let i = 1; i < lines.length; i++) {
    const cols = parseCsvLine(lines[i])
    const songId = cols[idIdx] || ''
    const ytRaw = cols[ytIdx] || ''
    const rowType = typeIdx >= 0 ? (cols[typeIdx] || '').toLowerCase() : ''
    if (!songId && !ytRaw) continue
    const ok = okIdx >= 0 ? (cols[okIdx] || '').trim() : ''
    rows.push({ line: i + 1, songId, ytRaw, yt: extractYtId(ytRaw), rowType, ok })
  }
  return rows
}

function loadCache() {
  if (!fs.existsSync(cachePath)) return {}
  try { return JSON.parse(fs.readFileSync(cachePath, 'utf8')) } catch { return {} }
}

function saveCache(cache) {
  fs.mkdirSync(path.dirname(cachePath), { recursive: true })
  fs.writeFileSync(cachePath, JSON.stringify(cache, null, 2))
}

async function fetchOembed(yt, cache) {
  if (!refresh && cache[yt]) return cache[yt]
  const url = `https://www.youtube.com/oembed?url=${encodeURIComponent(`https://www.youtube.com/watch?v=${yt}`)}&format=json`
  try {
    const res = await fetch(url, { headers: { 'User-Agent': 'LenLearnMVChecker/1.0' } })
    if (!res.ok) {
      const entry = { status: res.status, ok: false, title: null, channel: null, checkedAt: new Date().toISOString() }
      cache[yt] = entry
      return entry
    }
    const data = await res.json()
    const entry = {
      status: res.status,
      ok: true,
      title: String(data.title || '').trim(),
      channel: String(data.author_name || '').trim(),
      checkedAt: new Date().toISOString(),
    }
    cache[yt] = entry
    return entry
  } catch (err) {
    return { status: 0, ok: false, title: null, channel: null, error: String(err?.message || err), checkedAt: new Date().toISOString() }
  }
}

function stripSongTitle(ytTitle, songTitle) {
  const cleanTitle = String(songTitle || '').trim()
  if (!cleanTitle) return ytTitle
  const esc = cleanTitle.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  return ytTitle.replace(new RegExp(esc, 'ig'), ' ')
}

function titleNamesSong(ytTitle, songTitle) {
  const t = normText(ytTitle)
  return String(songTitle).split(/[()[\]/]/).map(normText).filter(x => x.length >= 2).some(x => t.includes(x))
}

function isChannelLikelyOfficial(channel, artist) {
  const ch = normText(channel)
  const art = normText(artist)
  if (!ch) return false
  if (ch.endsWith(' topic')) return false
  if (art && (ch.includes(art) || art.includes(ch))) return true
  const tokens = art.split(/\s+/).filter(w => w.length >= 3)
  if (tokens.some(w => ch.includes(w))) return true
  if (KNOWN_LABELS.some(l => ch.includes(l))) return true
  return ch.includes('official')
}

const music = JSON.parse(fs.readFileSync(musicPath, 'utf8'))
const byId = new Map(music.map(t => [t.id, t]))
const otherTitles = [...new Set(music.map(t => normText(t.title)).filter(t => t.length >= 3))]
function hasOtherSongAfterSeparator(ytTitle, currentSongTitle) {
  const parts = String(ytTitle || '').split(/ \+ | \/ | & /).slice(1)
  if (!parts.length) return null
  const cur = normText(currentSongTitle)
  for (const part of parts) {
    const seg = normText(part)
    if (!seg) continue
    for (const other of otherTitles) {
      if (other !== cur && (seg === other || seg.startsWith(other + ' '))) return other
    }
  }
  return null
}

if (!fs.existsSync(csvPath)) {
  console.log(`[${isDance ? 'dance' : 'mv'}] CSV not found at ${csvPath}`)
  console.log('Create the file with columns: song_id,yt')
  if (!fs.existsSync(outPath)) {
    fs.mkdirSync(path.dirname(outPath), { recursive: true })
    fs.writeFileSync(outPath, '[]')
  }
  const missingList = (isDance ? music.filter(t => t.genre === 'k-pop') : music).map(t => `- ${t.id} | ${t.artist} - ${t.title}`)
  fs.writeFileSync(reportPath, [
    `# ${isDance ? 'K-Pop Dance' : 'MV'} Report (${new Date().toISOString()})`,
    `CSV not found: ${csvPath}`,
    `Expected columns: song_id,yt`,
    '',
    `## Missing songs (${missingList.length})`,
    ...missingList,
  ].join('\n'))
  process.exit(0)
}

const allRows = readCsv(csvPath)
const rows = allRows.filter(r => !r.rowType || r.rowType === (isDance ? 'dance' : 'mv'))
const cache = loadCache()

// Pre-fetch oEmbed for unique valid YT IDs with concurrency = 4
const uniqueIds = [...new Set(rows.map(r => r.yt).filter(Boolean))]
const queue = uniqueIds.slice()
let fetched = 0
await Promise.all(Array.from({ length: 4 }, async () => {
  while (queue.length) {
    const yt = queue.shift()
    const had = !refresh && !!cache[yt]
    await fetchOembed(yt, cache)
    fetched++
    if (!had && fetched % 20 === 0) saveCache(cache)
  }
}))
saveCache(cache)

const accepted = []
const seenSong = new Set()
const failed = []
const uncertain = []
const relaxed = []

for (const row of rows) {
  const song = byId.get(row.songId)
  if (!song) {
    failed.push(`line ${row.line} | ${row.songId} | ${row.yt || row.ytRaw} -> song_id not found in music.json`)
    continue
  }
  if (isDance && song.genre !== 'k-pop') {
    failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt || row.ytRaw} -> genre is "${song.genre}", expected "k-pop"`)
    continue
  }
  if (!row.yt) {
    failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | "${row.ytRaw}" -> invalid YouTube ID`)
    continue
  }
  const oe = cache[row.yt]
  if (!oe || !oe.ok || oe.status !== 200) {
    failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt} -> oEmbed HTTP ${oe?.status ?? 0}`)
    continue
  }
  const titleWithoutSong = stripSongTitle(oe.title, song.title)
  const incRe = isDance ? DANCE_INCLUDE : MV_INCLUDE
  const excRe = isDance ? DANCE_EXCLUDE : MV_EXCLUDE
  let via = row.ok ? 'manual: ' + row.ok : 'keyword'
  if (!row.ok && !incRe.test(oe.title)) {
    if (!isDance && isChannelLikelyOfficial(oe.channel, song.artist) && !MV_NOT_VIDEO.test(titleWithoutSong) && titleNamesSong(oe.title, song.title)) via = 'official channel, no MV keyword'
  }
  if (isDance && via === 'keyword' && !incRe.test(oe.title) && STAGE_RE.test(oe.title) && isMusicShowChannel(oe.channel)) via = 'music show stage'
  if (via === 'keyword' && !incRe.test(oe.title)) {
    failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" [${oe.channel}] -> missing ${isDance ? 'Dance Practice / Choreography / Performance' : 'Official MV / M/V'} keyword`)
    continue
  }
  if (!row.ok && excRe.test(titleWithoutSong)) {
    const m = titleWithoutSong.match(excRe)
    failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" [${oe.channel}] -> excluded keyword "${m?.[0]}"`)
    continue
  }
  if (seenSong.has(song.id)) continue
  if (isDance) {
    const normClip = normText(oe.title)
    const normSong = normText(song.title)
    if (!row.ok && normSong && !normClip.includes(normSong)) {
      failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" [${oe.channel}] -> clip title does not contain song title`)
      continue
    }
    const other = hasOtherSongAfterSeparator(oe.title, song.title)
    if (other) {
      failed.push(`line ${row.line} | ${row.songId} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" [${oe.channel}] -> multi-song separator followed by "${other}"`)
      continue
    }
  }
  seenSong.add(song.id)
  if (via !== 'keyword') relaxed.push(`${song.id} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" | channel="${oe.channel}" -> ${via}`)
  if (!isChannelLikelyOfficial(oe.channel, song.artist)) {
    uncertain.push(`${song.id} (${song.artist} - ${song.title}) | ${row.yt} | "${oe.title}" | channel="${oe.channel}" -> ${isDance ? 'non-official channel' : 'channel name does not match artist/known label'}`)
  }
  accepted.push({
    id: song.id,
    yt: row.yt,
    ytTitle: oe.title,
    channel: oe.channel,
    dur: null,
  })
}

const targetPool = isDance ? music.filter(t => t.genre === 'k-pop') : music
const missing = targetPool.filter(t => !seenSong.has(t.id))

fs.mkdirSync(path.dirname(outPath), { recursive: true })
fs.writeFileSync(outPath, JSON.stringify(accepted, null, 2))

const report = [
  `# ${isDance ? 'K-Pop Dance' : 'MV'} Report (${new Date().toISOString()})`,
  `CSV: ${csvPath} (${rows.length} rows)`,
  `Accepted: ${accepted.length} | Failed checks: ${failed.length} | Uncertain channel: ${uncertain.length} | No usual keyword: ${relaxed.length} | Missing from pool: ${missing.length}/${targetPool.length}`,
  '',
  `## 1. Failed checks (${failed.length})`,
  ...(failed.length ? failed : ['(none)']),
  '',
  `## 2. Uncertain channel match — please verify by eye (${uncertain.length})`,
  ...(uncertain.length ? uncertain : ['(none)']),
  '',
  `## 2b. Accepted without the usual keyword — please verify by eye (${relaxed.length})`,
  ...(relaxed.length ? relaxed : ['(none)']),
  '',
  `## 3. Songs without a valid clip yet (${missing.length})`,
  ...missing.map(t => `${t.id} | ${t.artist} - ${t.title} [${t.genre}, ${t.fame}]`),
].join('\n')

fs.writeFileSync(reportPath, report)
console.log(`[${isDance ? 'dance' : 'mv'}] accepted=${accepted.length}, failed=${failed.length}, uncertain=${uncertain.length}, no-keyword=${relaxed.length}, missing=${missing.length}`)
console.log(`wrote ${outPath} and ${reportPath}`)
