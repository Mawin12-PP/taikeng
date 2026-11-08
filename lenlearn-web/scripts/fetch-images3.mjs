// Third pass for items that still have no image: alternative queries (English names from the Thai labels, "cosplay"/"film"/"singer").
import fs from 'node:fs'
const UA = { 'User-Agent': 'LenLearnImageFinder/1.0 (educational trivia project)' }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const BAD = /logo|poster|cover|icon|\bmap\b|flag|signature|diagram|stamp|screenshot|\bcd\b|album|wordmark|banner|\.svg|\.gif|\.tif|\.pdf|\.webm|\.ogv|book|magazine|scan|autograph|box art|boxart|single/i

async function search(q, need) {
  const url =
    'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=' +
    encodeURIComponent(q + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=960'
  for (let i = 0; i < 12; i++) {
    try {
      const r = await fetch(url, { headers: UA })
      if (r.status === 429) { const ra = Number(r.headers.get('retry-after') ?? 12); await sleep((ra + 3) * 1000); continue }
      const j = await r.json()
      const pages = Object.values(j.query?.pages ?? {}).sort((a, b) => a.index - b.index)
      for (const p of pages) {
        const ii = p.imageinfo?.[0]
        if (!ii || !/jpe?g|png/.test(ii.mime) || ii.width < 700 || BAD.test(p.title)) continue
        if (need && !p.title.toLowerCase().replace(/[^a-z0-9]/g, '').includes(need)) continue
        return { url: ii.thumburl || ii.url, title: p.title }
      }
      return null
    } catch { await sleep(1500) }
  }
  return null
}

const final = JSON.parse(fs.readFileSync('scripts/image-final.json', 'utf8'))
const pics = JSON.parse(fs.readFileSync('../data/Picture_MasterData.json', 'utf8'))
const have = new Set(JSON.parse(fs.readFileSync('public/data/pictures.json', 'utf8')).map(p => p.id))
const out = { pictures: {}, landmarks: {} }
const report = []

const suffix = { Anime: ' anime figure', Movie: ' film', Thai: ' Thai singer actor', Food: '', 'K-Pop': ' group', Anima: '', Every: '' }
for (const p of pics) {
  if (have.has(p.image_id)) continue
  const en = (p.answer_name.match(/\(([^)]*)\)/)?.[1] ?? p.answer_name).split('/')[0].trim().replace(/['!?.:]/g, '')
  const need = en.toLowerCase().split(/\s+/).filter(t => t.length > 2)[0]?.replace(/[^a-z0-9]/g, '')
  if (!need) { report.push('pic ' + p.answer_name + ' => skip (no latin name)'); continue }
  const tries = [en + (suffix[p.category.slice(0, 5)] ?? ''), en + ' cosplay', en + ' fan event']
  let f = null
  for (const q of tries) { f = await search(q, need); await sleep(1800); if (f) break }
  report.push('pic ' + en + ' => ' + (f?.title ?? 'NOT FOUND'))
  if (f) out.pictures[p.image_id] = f.url
}

const tr = JSON.parse(fs.readFileSync('../data/Transit_MasterData.json', 'utf8'))
for (const s of tr)
  for (let i = 0; i < (s.nearby_landmarks ?? []).length; i++) {
    const l = s.nearby_landmarks[i]
    const id = s.station_id + '_' + i
    if (final.landmarks[id]) continue
    const en = l.landmark_name.match(/\(([^)]*)\)/)?.[1]
    if (!en) continue
    const q = en.replace(/\s*\/.*$/, '').replace(/&/g, ' ')
    const need = q.toLowerCase().split(/\s+/).filter(t => t.length > 3)[0]?.replace(/[^a-z0-9]/g, '')
    const f = await search(q + ' Bangkok', need)
    await sleep(1800)
    report.push('lm ' + q + ' => ' + (f?.title ?? 'NOT FOUND'))
    if (f) out.landmarks[id] = f.url
  }

fs.writeFileSync('scripts/image-fixes3.json', JSON.stringify(out, null, 1))
fs.writeFileSync('scripts/image-fixes3-report.txt', report.join('\n'))
console.log('pictures', Object.keys(out.pictures).length, 'landmarks', Object.keys(out.landmarks).length)
