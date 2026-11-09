// Finds a working Wikimedia Commons photo for every Thai landmark (the master-data links are mostly dead).
// Output: scripts/thai-landmark-images.json  { code: url | null }
import fs from 'node:fs'
const UA = { 'User-Agent': 'LenLearnImageFinder/1.0 (educational trivia project)' }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const BAD = /logo|poster|cover|icon|\bmap\b|flag|signature|diagram|stamp|screenshot|album|wordmark|banner|\.svg|\.gif|\.tif|\.pdf|\.webm|\.ogv|book|magazine|scan|coat of arms|seal/i
const geo = JSON.parse(fs.readFileSync('../data/Geography_MasterData.json', 'utf8')).filter(x => x.type === 'thai_landmark')
const outPath = 'scripts/thai-landmark-images.json'
const out = fs.existsSync(outPath) ? JSON.parse(fs.readFileSync(outPath, 'utf8')) : {}

async function works(u) {
  try { const r = await fetch(u, { headers: UA }); const ok = r.ok && /image/.test(r.headers.get('content-type') ?? ''); await r.arrayBuffer(); return ok } catch { return false }
}
async function search(q, need) {
  const url = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch=' +
    encodeURIComponent(q + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=960'
  for (let i = 0; i < 10; i++) {
    try {
      const r = await fetch(url, { headers: UA })
      if (r.status === 429) { await sleep((Number(r.headers.get('retry-after') ?? 12) + 3) * 1000); continue }
      const j = await r.json()
      const pages = Object.values(j.query?.pages ?? {}).sort((a, b) => a.index - b.index)
      for (const p of pages) {
        const ii = p.imageinfo?.[0]
        if (!ii || !/jpe?g|png/.test(ii.mime) || ii.width < 700 || BAD.test(p.title)) continue
        if (need && !p.title.toLowerCase().replace(/[^a-z0-9]/g, '').includes(need)) continue
        return ii.thumburl || ii.url
      }
      return null
    } catch { await sleep(1500) }
  }
  return null
}
for (const x of geo) {
  if (out[x.code]) continue
  const cur = x.media_urls?.photo
  if (cur && (await works(cur))) { out[x.code] = cur; console.log('keep', x.code); continue }
  const en = x.name_en.replace(/\(.*?\)/g, ' ').replace(/[,'’]/g, ' ').trim()
  const alt = (x.name_en.match(/\(([^)]*)\)/)?.[1] ?? '').trim()
  const need = en.toLowerCase().split(/\s+/).filter(t => t.length > 3 && !/temple|national|park|wat|mount|beach|island|bridge/.test(t))[0]?.replace(/[^a-z0-9]/g, '')
  let f = null
  for (const q of [en + ' Thailand', alt && alt + ' Thailand', en]) {
    if (!q) continue
    f = await search(q, need); await sleep(1800)
    if (f && (await works(f))) break
    f = null
  }
  out[x.code] = f
  console.log(f ? 'found' : 'MISSING', x.code, en)
  fs.writeFileSync(outPath, JSON.stringify(out, null, 1))
}
fs.writeFileSync(outPath, JSON.stringify(out, null, 1))
console.log('done', Object.values(out).filter(Boolean).length, '/', geo.length)
