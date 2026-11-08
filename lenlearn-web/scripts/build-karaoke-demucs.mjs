// Real vocal removal with Demucs (htdemucs, two stems). Needs Python with demucs installed (see README).
// Usage: node scripts/build-karaoke-demucs.mjs [limit]
// For every song: download the preview, decode to wav, run Demucs in batches, keep the "no_vocals" stem as an mp3 in
// public/audio/karaoke/<id>.mp3 (replacing the centre-cut version). Resumable: finished ids are listed in scripts/karaoke-demucs-done.json.
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { spawn, spawnSync } from 'node:child_process'
import ffmpeg from 'ffmpeg-static'

const PY = process.env.PYTHON || path.join(process.env.LOCALAPPDATA ?? '', 'Programs/Python/Python312/python.exe')
const music = JSON.parse(fs.readFileSync('public/data/music.json', 'utf8'))
const limit = Number(process.argv[2] ?? 0)
const BATCH = 24
const [SHARD, SHARDS] = (process.env.SHARD ?? '0/1').split('/').map(Number)
const DONE = 'scripts/karaoke-demucs-done' + (SHARDS > 1 ? '-' + SHARD : '') + '.json'
// when sharded, also count songs finished by the other runs
const allDone = () => new Set(fs.readdirSync('scripts').filter(f => /^karaoke-demucs-done.*.json$/.test(f)).flatMap(f => JSON.parse(fs.readFileSync('scripts/' + f, 'utf8'))))
const done = new Set(fs.existsSync(DONE) ? JSON.parse(fs.readFileSync(DONE, 'utf8')) : [])
const work = path.join(os.tmpdir(), 'lenlearn-demucs' + (SHARDS > 1 ? '-' + SHARD : ''))
fs.mkdirSync(work, { recursive: true })
const outDir = 'public/audio/karaoke'
fs.mkdirSync(outDir, { recursive: true })

// most famous songs first, so a partial run still covers the songs players meet most
const rank = { 'mega-hit': 0, popular: 1, A: 2, S: 3 }
const everDone = allDone()
let list = music.filter(t => !everDone.has(t.id)).sort((a, b) => (rank[a.fame] ?? 4) - (rank[b.fame] ?? 4))
list = list.filter((_, i) => i % SHARDS === SHARD)
if (limit) list = list.slice(0, limit)
console.log('songs to process', list.length, 'already done', done.size)

const env = { ...process.env, PATH: path.dirname(ffmpeg) + path.delimiter + process.env.PATH, PYTHONIOENCODING: 'utf-8' }

async function toWav(t) {
  const src = path.join(work, t.id + '.src')
  const wav = path.join(work, t.id + '.wav')
  if (fs.existsSync(wav)) return wav
  const r = await fetch(t.audio, { headers: { 'User-Agent': 'LenLearnKaraoke/1.0' } })
  if (!r.ok) throw new Error('http ' + r.status)
  fs.writeFileSync(src, Buffer.from(await r.arrayBuffer()))
  const p = spawnSync(ffmpeg, ['-y', '-i', src, '-ar', '44100', '-ac', '2', wav], { stdio: 'ignore' })
  fs.rmSync(src, { force: true })
  if (p.status !== 0) throw new Error('ffmpeg')
  return wav
}

function demucs(files) {
  return new Promise(resolve => {
    const args = ['-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '--mp3', '--mp3-bitrate', '64', '-o', path.join(work, 'out'), ...files]
    const p = spawn(PY, args, { env, stdio: ['ignore', 'ignore', 'pipe'] })
    let err = ''
    p.stderr.on('data', d => { err += d; if (err.length > 4000) err = err.slice(-4000) })
    p.on('close', code => resolve({ code, err }))
  })
}

let finished = 0
const t0 = Date.now()
for (let i = 0; i < list.length; i += BATCH) {
  const chunk = list.slice(i, i + BATCH)
  const ready = []
  await Promise.all(chunk.map(async t => { try { ready.push({ t, wav: await toWav(t) }) } catch (e) { console.log('skip', t.id, e.message) } }))
  if (!ready.length) continue
  const { code, err } = await demucs(ready.map(r => r.wav))
  if (code !== 0) console.log('demucs error', err.split('\n').slice(-6).join('\n'))
  for (const { t, wav } of ready) {
    const stem = path.join(work, 'out', 'htdemucs', t.id, 'no_vocals.mp3')
    if (fs.existsSync(stem)) {
      fs.copyFileSync(stem, path.join(outDir, t.id + '.mp3'))
      done.add(t.id)
      finished++
    }
    fs.rmSync(wav, { force: true })
    fs.rmSync(path.join(work, 'out', 'htdemucs', t.id), { recursive: true, force: true })
  }
  fs.writeFileSync(DONE, JSON.stringify([...done]))
  const per = (Date.now() - t0) / 1000 / Math.max(1, finished)
  console.log(finished + '/' + list.length, 'songs,', per.toFixed(1) + ' s per song, about', Math.round(((list.length - finished) * per) / 60) + ' min left')
}
console.log('demucs done', done.size, 'of', music.length)
