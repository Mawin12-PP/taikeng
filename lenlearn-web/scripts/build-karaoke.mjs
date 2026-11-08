// Makes karaoke (vocals-reduced) versions of every song preview with a centre-cut filter.
// Vocals are usually panned to the centre, so subtracting left from right removes most of them; bass is kept.
// This is not true stem separation (Demucs): some songs keep faint vocals and mono recordings cannot be processed.
import fs from 'node:fs'
import path from 'node:path'
import { spawn } from 'node:child_process'
import ffmpeg from 'ffmpeg-static'

const outDir = 'public/audio/karaoke'
fs.mkdirSync(outDir, { recursive: true })
const music = JSON.parse(fs.readFileSync('public/data/music.json', 'utf8'))
const only = Number(process.argv[2] ?? 0)
const list = only ? music.slice(0, only) : music

const FILTER =
  '[0:a]aformat=channel_layouts=stereo,asplit=2[a][b];' +
  '[a]pan=mono|c0=0.5*c0+0.5*c1,lowpass=f=200[lo];' +
  '[b]pan=mono|c0=c0-c1,highpass=f=200,volume=1.6[hi];' +
  '[lo][hi]amix=inputs=2:normalize=0,volumedetect'

function run(args) {
  return new Promise(resolve => {
    const p = spawn(ffmpeg, args, { stdio: ['ignore', 'ignore', 'pipe'] })
    let err = ''
    p.stderr.on('data', d => (err += d))
    p.on('close', code => resolve({ code, err }))
  })
}

const ok = []
const skipped = []
let done = 0
async function one(t) {
  const out = path.join(outDir, t.id + '.mp3')
  if (fs.existsSync(out)) { ok.push(t.id); return }
  const tmp = path.join(outDir, t.id + '.src')
  try {
    const r = await fetch(t.audio, { headers: { 'User-Agent': 'LenLearnKaraoke/1.0' } })
    if (!r.ok) throw new Error('http ' + r.status)
    fs.writeFileSync(tmp, Buffer.from(await r.arrayBuffer()))
    const { code, err } = await run(['-y', '-i', tmp, '-filter_complex', FILTER, '-ac', '1', '-b:a', '56k', '-f', 'mp3', out])
    const max = Number((err.match(/max_volume: (-?[\d.]+) dB/) ?? [])[1] ?? 0)
    if (code !== 0 || max < -40) { fs.rmSync(out, { force: true }); skipped.push(t.id); return }
    ok.push(t.id)
  } catch (e) {
    skipped.push(t.id)
  } finally {
    fs.rmSync(tmp, { force: true })
    if (++done % 50 === 0) console.log(done + '/' + list.length, 'ok', ok.length)
  }
}

const queue = list.slice()
await Promise.all(Array.from({ length: 4 }, async () => { while (queue.length) await one(queue.shift()) }))
fs.writeFileSync('public/data/karaoke.json', JSON.stringify(ok))
console.log('karaoke ready', ok.length, 'skipped', skipped.length)
