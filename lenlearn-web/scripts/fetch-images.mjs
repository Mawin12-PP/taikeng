// Finds real, working Wikimedia Commons photos for Picture Reveal answers and station landmarks.
// Writes scripts/image-fixes.json and prints a review table (answer -> chosen file) so a human can sanity-check matches.
import fs from 'node:fs'

const UA = { 'User-Agent': 'LenLearnImageFinder/1.0 (educational trivia project; contact: local)' }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const BAD = /logo|poster|cover|icon|\bmap\b|flag|signature|diagram|stamp|screenshot|\bcd\b|album|wordmark|banner|\.svg|\.gif|\.tif|\.pdf|\.webm|\.ogv|book|magazine|scan|textlogo|autograph|box art|boxart/i

const CACHE = 'scripts/image-cache.json'
const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {}
const save = () => fs.writeFileSync(CACHE, JSON.stringify(cache))
async function search(q, opts = {}) {
  const k = q + '|' + (opts.need ?? []).join(',')
  if (k in cache) return cache[k]
  const r = await search0(q, opts)
  if (r !== undefined) { cache[k] = r; save() }
  return r ?? null
}
async function search0(q, { need = [], limit = 20 } = {}) {
  const url =
    'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=' + limit +
    '&gsrsearch=' + encodeURIComponent(q + ' filetype:bitmap') +
    '&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=960'
  for (let i = 0; i < 12; i++) {
    try {
      const r = await fetch(url, { headers: UA })
      if (r.status === 429) { const ra = Number(r.headers.get('retry-after') ?? 12); console.log('429 wait', ra); await sleep((ra + 3) * 1000); continue }
      const j = await r.json()
      const pages = Object.values(j.query?.pages ?? {}).sort((a, b) => a.index - b.index)
      for (const p of pages) {
        const ii = p.imageinfo?.[0]
        if (!ii || !/jpe?g|png/.test(ii.mime) || ii.width < 700 || BAD.test(p.title)) continue
        const t = p.title.toLowerCase()
        if (need.length && !need.some(n => t.includes(n))) continue
        return { url: ii.thumburl || ii.url, title: p.title }
      }
      return null
    } catch { await sleep(1500) }
  }
  return undefined
}

const root = JSON.parse(fs.readFileSync('../data/Picture_MasterData.json', 'utf8'))
const fixes = { pictures: {}, landmarks: {} }
const report = []

// ---- pictures ----
for (const p of root) {
  const en = (p.answer_name.match(/\(([^)]*)\)/)?.[1] ?? p.answer_name).split('/')[0].trim()
  const key = en.replace(/['!?.:]/g, '')
  const tokens = key.toLowerCase().split(/\s+/).filter(t => t.length > 2)
  const found = await search(key, { need: tokens.slice(0, 2) })
  report.push(['pic', p.category.slice(0, 5), p.answer_name, found?.title ?? 'NOT FOUND'])
  if (found) fixes.pictures[p.image_id] = found.url
  await sleep(1800)
}

// ---- station landmarks ----
const tr = JSON.parse(fs.readFileSync('../data/Transit_MasterData.json', 'utf8'))
for (const s of tr) {
  for (let i = 0; i < (s.nearby_landmarks ?? []).length; i++) {
    const l = s.nearby_landmarks[i]
    const id = s.station_id + '_' + i
    const m = l.image_url.match(/\/([^/]+)\/\d+px-/)
    const base = m ? decodeURIComponent(m[1]).replace(/\.[a-z]+$/i, '').replace(/_/g, ' ') : ''
    const tokens = base.toLowerCase().split(/\s+/).filter(t => t.length > 3 && t !== 'bangkok')
    const found = (await search(base, { need: tokens.slice(0, 1) })) ?? (await search(base.replace(/ Bangkok$/i, '') + ' Bangkok'))
    report.push(['lm', s.station_name_th, l.landmark_name, found?.title ?? 'NOT FOUND'])
    if (found) fixes.landmarks[id] = found.url
    await sleep(1800)
  }
}

fs.writeFileSync('scripts/image-fixes.json', JSON.stringify(fixes, null, 1))
fs.writeFileSync('scripts/image-fixes-report.txt', report.map(r => r.join(' | ')).join('\n'))
console.log('pictures', Object.keys(fixes.pictures).length, '/', root.length, ' landmarks', Object.keys(fixes.landmarks).length, '/ 64')
