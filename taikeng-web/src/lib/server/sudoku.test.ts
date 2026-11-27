import { test } from 'node:test'
import assert from 'node:assert/strict'
import { geometry, parse, solve, format } from '../sudoku/core.ts'
import { claimCheck, startCheck, spendHelp, addCoins, readPuzzle } from './sudoku.ts'

const P9 = '53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79'
const g = geometry('9')
const SOL = format(g, solve(g, parse(g, P9))!)
const now = 1_800_000_000_000
const tok = (t0 = now - 61_000, k = 'd:9:2026-11-27:e', exp = now + 1000) => ({ k, t0, exp })

test('claimCheck accepts a correct, slow-enough solve', () => {
  assert.deepEqual(claimCheck({ token: tok(), grid: SOL, now, puzzle: P9 }), { ok: true, reward: 5 })
  assert.deepEqual(claimCheck({ token: tok(now - 181_000, 'd:9:2026-11-27:h'), grid: SOL, now, puzzle: P9 }), { ok: true, reward: 15 })
})

test('claimCheck rejects bad claims', () => {
  const wrongGiven = '1' + SOL.slice(1)
  const unsolved = SOL.slice(0, 80) + '.'
  for (const i of [
    { token: tok(now - 10_000), grid: SOL, now, puzzle: P9 }, // too fast
    { token: tok(), grid: wrongGiven, now, puzzle: P9 },
    { token: tok(), grid: unsolved, now, puzzle: P9 },
    { token: tok(undefined, undefined, now - 1), grid: SOL, now, puzzle: P9 }, // expired
    { token: tok(), grid: SOL, now, puzzle: null },
    { token: null, grid: SOL, now, puzzle: P9 },
    { token: tok(undefined, 'f:9:e:1'), grid: SOL, now, puzzle: P9 }, // unlimited never pays
  ]) {
    const r = claimCheck(i)
    assert.ok(!r.ok && r.status === 400, JSON.stringify(r))
  }
})

test('startCheck allows only available dailies', () => {
  assert.equal(startCheck('f:9:e:1', '2026-11-27').ok, false)
  assert.equal(startCheck('d:9:2026-11-28:e', '2026-11-27').ok, false)
  assert.equal(startCheck('d:9:2026-11-27:e', '2026-11-27').ok, true)
})

test('spendHelp deducts or refuses', () => {
  const w = { b: 4, t: 10, d: '', e: 0, ed: '', id: 'x' }
  const a = spendHelp(w, 'check'); assert.ok(a.ok && a.wallet.b === 1)
  const b = spendHelp(w, 'reveal'); assert.ok(!b.ok && b.status === 402 && b.need === 1)
  const c = spendHelp(w, 'free'); assert.ok(!c.ok && c.status === 400)
  assert.equal(w.b, 4) // input wallet untouched
})

test('addCoins respects the daily cap and resets on a new day', () => {
  const w = { b: 0, t: 0, d: '', e: 295, ed: '2026-11-27', id: 'x' }
  assert.equal(addCoins(w, 10, '2026-11-27', 300).gained, 5)
  assert.equal(addCoins(w, 10, '2026-11-28', 300).gained, 10)
})

test('readPuzzle', () => {
  assert.equal(readPuzzle('d:9:2026-11-27:e', () => ({ '2026-11-27': { e: P9 } })), P9)
  assert.equal(readPuzzle('d:9:2026-11-27:e', () => { throw new Error('missing') }), null)
  assert.equal(readPuzzle('nonsense', () => ({})), null)
})
