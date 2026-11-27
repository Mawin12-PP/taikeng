import { test } from 'node:test'
import assert from 'node:assert/strict'
import { geometry, parse, format, countSolutions, solve, isSolved, conflicts, symbol, fromSymbol } from './core.ts'
import { grade, makePuzzle, mulberry32 } from './gen.ts'

export const P9 = '53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79'

test('geometry sizes', () => {
  assert.deepEqual([geometry('9').count, geometry('9').units.length, geometry('9').peers[0].length], [81, 27, 20])
  assert.deepEqual([geometry('16').count, geometry('16').units.length, geometry('16').peers[0].length], [256, 48, 39])
  const s = geometry('samurai')
  assert.equal(s.count, 369)
  assert.equal(s.units.length, 5 * 27 - 4)
  assert.ok(s.subgrids.length === 5 && s.subgrids.every(x => x.length === 81))
  assert.equal(s.subgrids[2][0], s.subgrids[0][6 * 9 + 6]) // centre grid's top-left is grid 0's (6,6)
})

test('solves and counts a classic 9x9', () => {
  const g = geometry('9')
  const sol = solve(g, parse(g, P9))!
  assert.equal(countSolutions(g, parse(g, P9)), 1)
  assert.ok(isSolved(g, sol))
  assert.equal(format(g, parse(g, P9)), P9)
  // two solutions: blank the 4 cells of a swappable rectangle in the solved grid
  const two = Int8Array.from(sol)
  const [a, b] = [0, 1].map(c => sol[c]) // row 0 cols 0,1 hold a,b; find a row with b,a in the same cols
  const r = [...Array(9).keys()].find(r => r > 2 && sol[r * 9] === b && sol[r * 9 + 1] === a)
  if (r != null) { for (const c of [0, 1, r * 9, r * 9 + 1]) two[c] = 0; assert.equal(countSolutions(g, two), 2) }
})

test('conflicts and symbols', () => {
  const g = geometry('9')
  assert.deepEqual([...conflicts(g, parse(g, '55' + '.'.repeat(79)))].sort(), [0, 1])
  assert.equal(symbol(16), 'G')
  assert.equal(fromSymbol('g', 16), 16)
  assert.equal(fromSymbol('A', 9), 0)
})

test('grade: classic puzzle is easy', () => {
  const g = geometry('9')
  assert.equal(grade(g, parse(g, P9)), 'e')
})

test('same seed, same puzzle', () => {
  const g = geometry('9')
  assert.deepEqual(makePuzzle(g, mulberry32(7), ['m']), makePuzzle(g, mulberry32(7), ['m']))
})

for (const [kind, want] of [['9', ['h']], ['16', ['m', 'e']], ['samurai', ['m', 'e']]] as const) {
  test(`makePuzzle ${kind}: unique and graded`, () => {
    const g = geometry(kind)
    const r = makePuzzle(g, mulberry32(1), [...want])!
    assert.ok(r, 'no puzzle')
    assert.equal(r.puzzle.length, g.count)
    assert.equal(grade(g, parse(g, r.puzzle), want[0]), r.level) // finishing by sound deductions means one solution
    // brute-force uniqueness is fast only on 9x9 (16x16 takes ~40 s)
    if (kind === '9') assert.equal(countSolutions(g, parse(g, r.puzzle)), 1)
  })
}
