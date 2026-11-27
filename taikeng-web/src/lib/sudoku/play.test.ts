import { test } from 'node:test'
import assert from 'node:assert/strict'
import { geometry, parse, solve } from './core.ts'
import { newPlay, reduce, digitDone, revealTarget, wrongCells, type Action, type PlayState } from './play.ts'
import { keyOf, parseKey, dailyAvailable, todayBkk, dailyFile, pickPuzzle, shareText } from './catalog.ts'
import { streak, playedDays, loadAll, saveAll, type Result } from './save.ts'

const P9 = '53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79'
const g = geometry('9')
const sol = solve(g, parse(g, P9))!
const run = (s: PlayState, ...as: Action[]) => as.reduce((x, a) => reduce(g, sol, x, a), s)
const start = () => newPlay('k', g, P9)

test('digit sets, same digit clears, notes removed from peers only', () => {
  let s = run(start(), { t: 'toggleNotes' }, { t: 'select', cell: 2 }, { t: 'digit', v: 4 }, { t: 'select', cell: 40 }, { t: 'digit', v: 4 }, { t: 'toggleNotes' })
  s = run(s, { t: 'select', cell: 3 }, { t: 'digit', v: 4 })
  assert.equal(s.values[3], 4)
  assert.equal(s.notes[2] & 8, 0) // cell 2 shares row 0 with cell 3
  assert.equal(s.notes[40] & 8, 8) // cell 40 is not a peer
  assert.equal(run(s, { t: 'digit', v: 4 }).values[3], 0)
})

test('given and revealed cells cannot change', () => {
  let s = run(start(), { t: 'select', cell: 0 }, { t: 'digit', v: 1 }, { t: 'erase' })
  assert.equal(s.values[0], 5)
  s = run(s, { t: 'reveal', cell: 2, v: sol[2] }, { t: 'select', cell: 2 }, { t: 'digit', v: 1 }, { t: 'erase' })
  assert.equal(s.values[2], sol[2])
})

test('undo restores values but keeps a revealed cell', () => {
  const s = run(start(), { t: 'select', cell: 3 }, { t: 'digit', v: 6 }, { t: 'reveal', cell: 2, v: sol[2] }, { t: 'undo' })
  assert.equal(s.values[3], 0)
  assert.equal(s.values[2], sol[2])
})

test('history capped at 500', () => {
  let s = run(start(), { t: 'select', cell: 3 })
  for (let i = 0; i < 600; i++) s = run(s, { t: 'digit', v: 6 })
  assert.equal(s.history.length, 500)
})

test('done only when equal to the solution; wrongFull otherwise; tick stops after done', () => {
  let s = start()
  for (let c = 0; c < 81; c++) if (!s.given[c]) s = run(s, { t: 'select', cell: c }, { t: 'digit', v: c === 2 ? (sol[2] % 9) + 1 : sol[c] })
  assert.ok(s.wrongFull && !s.done)
  s = run(s, { t: 'select', cell: 2 }, { t: 'erase' }, { t: 'digit', v: sol[2] })
  assert.ok(s.done && !s.wrongFull)
  assert.equal(run(s, { t: 'tick', dt: 5 }).elapsed, s.elapsed)
})

test('check marks wrong cells; changing the cell clears its mark', () => {
  let s = run(start(), { t: 'select', cell: 2 }, { t: 'digit', v: (sol[2] % 9) + 1 })
  s = run(s, { t: 'check', wrong: wrongCells(s, sol) })
  assert.deepEqual(s.marked, [2])
  assert.equal(s.helps.check, 1)
  assert.deepEqual(run(s, { t: 'erase' }).marked, [])
})

test('revealTarget and digitDone', () => {
  const s = run(start(), { t: 'select', cell: 2 })
  assert.equal(revealTarget(s), 2)
  const sel = run(s, { t: 'select', cell: 0 })
  assert.equal(sel.values[revealTarget(sel, () => 0)!], 0)
  assert.equal(digitDone(sol, start(), 5), false)
})

test('keys round-trip; bad keys rejected', () => {
  for (const k of ['d:9:2026-11-27:h', 'd:samurai:2026-12-01', 'f:9:e:12', 'f:16:299']) assert.equal(keyOf(parseKey(k)!), k)
  for (const k of ['d:9:2026-11-27', 'd:16:2026-11-27:m', 'x:9:1', 'f:9:z:1', 'd:9:2026-13-01:e', 'f:16:-1', 'f:16:300']) assert.equal(parseKey(k), null)
})

test('dates', () => {
  assert.equal(dailyAvailable('2026-10-31', '2026-11-27'), false)
  assert.equal(dailyAvailable('2026-11-27', '2026-11-27'), true)
  assert.equal(dailyAvailable('2026-11-28', '2026-11-27'), false)
  assert.equal(dailyAvailable('2028-12-31', '2029-01-05'), false)
  assert.equal(todayBkk(new Date('2026-11-27T16:59:00Z')), '2026-11-27')
  assert.equal(todayBkk(new Date('2026-11-27T17:00:00Z')), '2026-11-28')
  assert.equal(dailyFile('16', '2026-11-27'), 'daily-16-2026-11.json')
  assert.equal(pickPuzzle(parseKey('d:9:2026-11-27:m')!, { '2026-11-27': { e: 'a', m: 'b', h: 'c' } }), 'b')
  assert.equal(pickPuzzle(parseKey('f:16:1')!, ['a', 'b']), 'b')
  assert.equal(pickPuzzle(parseKey('d:9:2026-11-27:m')!, {}), null)
})

test('shareText', () => {
  assert.equal(shareText(parseKey('d:9:2026-12-01:h')!, 754, { check: 0, reveal: 0 }), 'ทายเก่ง Sudoku 9×9 ยาก 1 ธ.ค. 2569 · 12:34 · ไม่ใช้ตัวช่วย')
  assert.match(shareText(parseKey('d:samurai:2026-12-01')!, 60, { check: 1, reveal: 2 }), /^ทายเก่ง Sudoku ซามูไร 1 ธ.ค. 2569 · 1:00 · ใช้ตัวช่วย 3 ครั้ง$/)
})

test('streak counts only same-day finishes', () => {
  const r = (key: string, finishedOn: string): Result => ({ key, finishedOn, seconds: 1, helps: { check: 0, reveal: 0 }, coins: 0 })
  const results = { a: r('d:9:2026-11-25:e', '2026-11-25'), b: r('d:16:2026-11-26', '2026-11-26'), c: r('d:9:2026-11-27:h', '2026-11-28'), d: r('f:9:e:1', '2026-11-27') }
  assert.equal(streak(results, '2026-11-27'), 2)
  assert.equal(streak(results, '2026-11-28'), 0)
  assert.deepEqual([...playedDays(results)].sort(), ['2026-11-25', '2026-11-26', '2026-11-27'])
})

test('storage failures never throw', () => {
  const bad = { getItem() { throw new Error('denied') }, setItem() { throw new Error('denied') } } as unknown as Storage
  assert.deepEqual(loadAll(bad), { v: 1, playing: {}, results: {} })
  assert.equal(saveAll(loadAll(bad), bad), false)
  const junk = { getItem: () => '{"v":2}' } as unknown as Storage
  assert.deepEqual(loadAll(junk), { v: 1, playing: {}, results: {} })
})
