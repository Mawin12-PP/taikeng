// Checks every external image/audio URL used by the game packs and writes scripts/dead-links.json
import fs from 'node:fs'
import path from 'node:path'

const dir = path.resolve('public/data')
const read = n => JSON.parse(fs.readFileSync(path.join(dir, n + '.json'), 'utf8'))

const jobs = []
const add = (pack, id, field, url, kind) => url && jobs.push({ pack, id, field, url, kind })
for (const c of read('countries')) add('countries', c.id, 'flag', c.flag, 'img')
for (const l of read('landmarks')) add('landmarks', l.id, 'photo', l.photo, 'img')
for (const m of read('music')) { add('music', m.id, 'audio', m.audio, 'audio'); add('music', m.id, 'cover', m.cover, 'img') }
for (const l of read('logos')) add('logos', l.id, 'url', l.url, 'img')
for (const e of read('english')) if (e.img) add('english', e.id, 'img', e.img, 'img')
for (const l of read('station-landmarks')) add('station-landmarks', l.id, 'img', l.img, 'img')
for (const p of read('pictures')) add('pictures', p.id, 'img', p.img, 'img')
for (const p of read('phonetic')) add('phonetic', p.id, 'audio', p.audio, 'audio')

const dead = []
let done = 0
async function check(j) {
  try {
    const ctl = new AbortController()
    const t = setTimeout(() => ctl.abort(), 15000)
    let r = await fetch(j.url, { method: 'GET', headers: { Range: 'bytes=0-1023', 'User-Agent': 'LenLearnLinkAudit/1.0 (educational trivia project)' }, signal: ctl.signal, redirect: 'follow' })
    for (let i = 0; i < 4 && r.status === 429; i++) { await new Promise(s => setTimeout(s, 2000 * (i + 1))); r = await fetch(j.url, { method: 'GET', headers: { Range: 'bytes=0-1023', 'User-Agent': 'LenLearnLinkAudit/1.0 (educational trivia project)' }, signal: ctl.signal, redirect: 'follow' }) }
    clearTimeout(t)
    if (r.status === 404 || r.status === 400 || r.status === 410) dead.push({ ...j, status: r.status })
    else await r.arrayBuffer()
  } catch (e) {
    /* timeouts and rate limits are not treated as dead */
  }
  if (++done % 200 === 0) console.log(done + '/' + jobs.length)
}
const queue = jobs.slice()
await Promise.all(Array.from({ length: 6 }, async () => { while (queue.length) await check(queue.shift()) }))
fs.writeFileSync('scripts/dead-links.json', JSON.stringify(dead, null, 1))
const by = {}
for (const d of dead) by[d.pack + '.' + d.field] = (by[d.pack + '.' + d.field] ?? 0) + 1
console.log('checked', jobs.length, 'dead', dead.length, by)
