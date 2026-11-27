// Human-style grader and puzzle generator.
// A puzzle the grader finishes has exactly one solution (every step is a sound deduction), so digging
// cells while the grader still finishes gives unique puzzles without a separate uniqueness search.
import { fullGrid, type Geometry } from './core.ts'

export type Level = 'e' | 'm' | 'h'
const RANK: Record<Level, number> = { e: 0, m: 1, h: 2 }
const LEVELS: Level[] = ['e', 'm', 'h']
const HARD_MID = 4
const bits = (m: number) => { let k = 0; while (m) { m &= m - 1; k++ } return k }

function combos<T>(xs: T[], k: number, f: (pick: T[]) => boolean | void): boolean {
  const pick: T[] = []
  const go = (i: number): boolean => {
    if (pick.length === k) return !!f(pick)
    for (let j = i; j < xs.length; j++) { pick.push(xs[j]); if (go(j + 1)) return true; pick.pop() }
    return false
  }
  return go(0)
}

/** Hardest technique tier needed: e = singles; m = + locked candidates, pairs; h = + triples, X-Wing. null = cannot finish. */
export function grade(g: Geometry, puzzle: ArrayLike<number>, max: Level = 'h'): Level | null {
  return run(g, puzzle, max).level
}
/** The solution, found by the same deductions (fast even for 16x16 and samurai, unlike brute force). */
export const solution = (g: Geometry, puzzle: ArrayLike<number>) => { const r = run(g, puzzle, 'h'); return r.level ? r.vals : null }

function run(g: Geometry, puzzle: ArrayLike<number>, max: Level): { level: Level | null; vals: Int8Array } {
  const vals = Int8Array.from(puzzle as ArrayLike<number>)
  const full = (1 << g.n) - 1
  const cand = new Int32Array(g.count)
  for (let c = 0; c < g.count; c++) if (!vals[c]) {
    let m = full
    for (const p of g.peers[c]) if (vals[p]) m &= ~(1 << (vals[p] - 1))
    cand[c] = m
  }
  const place = (c: number, v: number) => {
    vals[c] = v; cand[c] = 0
    for (const p of g.peers[c]) cand[p] &= ~(1 << (v - 1))
  }
  const remove = (cells: Iterable<number>, mask: number) => {
    let hit = false
    for (const c of cells) if (cand[c] & mask) { cand[c] &= ~mask; hit = true }
    return hit
  }
  const singles = () => {
    let hit = false
    for (let c = 0; c < g.count; c++) if (!vals[c] && bits(cand[c]) === 1) { place(c, 31 - Math.clz32(cand[c]) + 1); hit = true }
    for (const u of g.units) for (let d = 0; d < g.n; d++) {
      const b = 1 << d
      let only = -1, k = 0
      for (const c of u) if (cand[c] & b) { only = c; k++ }
      if (k === 1 && !vals[only]) { place(only, d + 1); hit = true }
    }
    return hit
  }
  // pointing and box-line: a digit confined to the overlap of two units is removed from the rest of the other unit
  const locked = () => {
    for (let a = 0; a < g.units.length; a++) for (let d = 0; d < g.n; d++) {
      const b = 1 << d
      const cells = g.units[a].filter(c => cand[c] & b)
      if (cells.length < 2) continue
      for (const o of g.cellUnits[cells[0]]) {
        if (o === a || !cells.every(c => g.cellUnits[c].includes(o))) continue
        if (remove(g.units[o].filter(c => !cells.includes(c)), b)) return true
      }
    }
    return false
  }
  const subsets = (k: number) => {
    for (const u of g.units) {
      const open = u.filter(c => !vals[c])
      if (open.length <= k) continue
      if (combos(open, k, pick => {
        let m = 0
        for (const c of pick) m |= cand[c]
        return bits(m) === k && remove(open.filter(c => !pick.includes(c)), m)
      })) return true
      const digits: number[] = []
      for (let d = 0; d < g.n; d++) if (open.some(c => cand[c] & (1 << d))) digits.push(d)
      if (combos(digits, k, pick => {
        const m = pick.reduce((s, d) => s | (1 << d), 0)
        const where = open.filter(c => cand[c] & m)
        if (where.length !== k) return false
        let hit = false
        for (const c of where) if (cand[c] & ~m) { cand[c] &= m; hit = true }
        return hit
      })) return true
    }
    return false
  }
  const xwing = () => {
    for (const [lines, cross] of [[g.rows, g.cols], [g.cols, g.rows]]) for (let d = 0; d < g.n; d++) {
      const b = 1 << d
      const two = lines.map(l => l.filter(c => cand[c] & b)).filter(x => x.length === 2)
      for (let i = 0; i < two.length; i++) for (let j = i + 1; j < two.length; j++) {
        const [a1, a2] = two[i], [b1, b2] = two[j]
        const u1 = cross.find(u => u.includes(a1) && u.includes(b1)), u2 = cross.find(u => u.includes(a2) && u.includes(b2))
        if (!u1 || !u2 || u1 === u2) continue
        const keep = [a1, a2, b1, b2]
        if (remove([...u1, ...u2].filter(c => !keep.includes(c)), b)) return true
      }
    }
    return false
  }
  let level = 0, mid = 0
  for (;;) {
    if (vals.every(Boolean)) return { level: LEVELS[level], vals }
    if (singles()) continue
    if (RANK[max] >= 1 && (locked() || subsets(2))) {
      // many medium steps also make a puzzle hard: pure triple/X-Wing puzzles are too rare to fill a daily bank
      if (++mid >= HARD_MID && RANK[max] >= 2) level = 2
      else level = Math.max(level, 1)
      continue
    }
    if (RANK[max] >= 2 && (subsets(3) || xwing())) { level = 2; continue }
    return { level: null, vals }
  }
}

export function mulberry32(seed: number): () => number {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function makePuzzle(g: Geometry, rnd: () => number, want: Level[], tries = 50): { puzzle: string; level: Level } | null {
  const max = want.reduce((a, b) => (RANK[b] > RANK[a] ? b : a))
  for (let t = 0; t < tries; t++) {
    const sol = fullGrid(g, rnd), p = Int8Array.from(sol)
    const order = Array.from({ length: g.count }, (_, i) => i)
    for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]] }
    for (const c of order) {
      const v = p[c]
      p[c] = 0
      if (!grade(g, p, max)) p[c] = v
    }
    const level = grade(g, p, max)!
    // a fully dug easy puzzle is easy but long; give easy ones about 36 of 81 clues back (more cells only make it easier)
    if (level === 'e') for (const c of order) if (p.filter(Boolean).length < g.count * 0.44 && !p[c]) p[c] = sol[c]
    if (want.includes(level)) return { puzzle: Array.from(p, v => (v ? '123456789ABCDEFG'[v - 1] : '.')).join(''), level }
  }
  return null
}
