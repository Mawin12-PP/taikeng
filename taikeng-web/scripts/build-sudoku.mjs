// Builds the Sudoku puzzle bank: public/data/sudoku/daily-<kind>-<YYYY-MM>.json and pool-<kind>.json.
// Seeds are fixed, so a rerun writes identical files. Run: npm run sudoku [-- --only=9|16|samurai]
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'
import { geometry, parse } from '../src/lib/sudoku/core.ts'
import { makePuzzle, mulberry32, grade } from '../src/lib/sudoku/gen.ts'
import { START, DAYS, POOL, dailyFile, poolFile } from '../src/lib/sudoku/catalog.ts'

const seedOf = s => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0 }
const wantOf = (kind, level) => (kind === '9' ? [level] : ['m', 'e'])

if (!isMainThread) {
  for (const job of workerData) {
    const g = geometry(job.kind)
    const r = makePuzzle(g, mulberry32(seedOf(job.id)), wantOf(job.kind, job.level), 200)
    parentPort.postMessage({ id: job.id, puzzle: r?.puzzle ?? null })
  }
} else {
  const only = process.argv.find(a => a.startsWith('--only='))?.slice(7)
  const kinds = only ? [only] : ['9', '16', 'samurai']
  const out = path.resolve('public/data/sudoku')
  fs.mkdirSync(out, { recursive: true })
  const days = Array.from({ length: DAYS }, (_, i) => new Date(Date.parse(START + 'T00:00:00Z') + i * 86_400_000).toISOString().slice(0, 10))

  for (const kind of kinds) {
    const t0 = Date.now()
    const levels = kind === '9' ? ['e', 'm', 'h'] : ['m']
    const jobs = []
    for (const d of days) for (const level of levels) jobs.push({ id: `d:${kind}:${d}:${level}`, kind, level })
    for (const level of levels) for (let i = 0; i < POOL[kind]; i++) jobs.push({ id: `f:${kind}:${level}:${i}`, kind, level })
    const n = Math.max(1, (os.availableParallelism?.() ?? os.cpus().length) - 1)
    const got = new Map()
    await Promise.all(Array.from({ length: n }, (_, w) => new Promise((ok, bad) => {
      const worker = new Worker(new URL(import.meta.url), { workerData: jobs.filter((_, i) => i % n === w) })
      worker.on('message', m => { got.set(m.id, m.puzzle); if (got.size % 200 === 0) process.stdout.write(`\r${kind}: ${got.size}/${jobs.length}`) })
      worker.on('error', bad)
      worker.on('exit', ok)
    })))
    process.stdout.write('\n')

    // write: daily files per month, one pool file
    const months = {}
    for (const d of days) {
      const f = dailyFile(kind, d)
      const one = l => got.get(`d:${kind}:${d}:${l}`)
      ;(months[f] ??= {})[d] = kind === '9' ? { e: one('e'), m: one('m'), h: one('h') } : one('m')
    }
    for (const [f, data] of Object.entries(months)) fs.writeFileSync(path.join(out, f), JSON.stringify(data))
    const pool = l => Array.from({ length: POOL[kind] }, (_, i) => got.get(`f:${kind}:${l}:${i}`))
    fs.writeFileSync(path.join(out, poolFile(kind)), JSON.stringify(kind === '9' ? { e: pool('e'), m: pool('m'), h: pool('h') } : pool('m')))

    // validate: every slot filled, graded as stored, no duplicates across the whole bank of this kind
    const g = geometry(kind), seen = new Set()
    let errors = 0, bytes = 0
    for (const [id, p] of got) {
      const level = id.split(':')[id.startsWith('d:') ? 3 : 2]
      const ok = typeof p === 'string' && p.length === g.count && wantOf(kind, level).includes(grade(g, parse(g, p), kind === '9' ? level : 'm')) && !seen.has(p)
      if (!ok) { errors++; console.log('bad', id) }
      seen.add(p)
    }
    for (const f of fs.readdirSync(out)) if (f.includes(`-${kind}`)) bytes += fs.statSync(path.join(out, f)).size
    console.log(`${kind}: ${got.size} puzzles, ${(bytes / 1024).toFixed(0)} KB, ${errors} errors, ${((Date.now() - t0) / 1000).toFixed(0)} s`)
    if (errors) process.exitCode = 1
  }
}
