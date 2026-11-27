// Board-agnostic Sudoku core: a board is a list of cells plus units (rows, columns, boxes) that must not repeat.
// Shared by the game, the puzzle-bank script (scripts/build-sudoku.mjs) and the server routes.

export type Kind = '9' | '16' | 'samurai'
export type Geometry = {
  kind: Kind
  n: number // digits per unit: 9 or 16
  count: number // cells
  width: number // layout grid side: 9, 16 or 21
  pos: [number, number][] // [row, col] in the layout grid
  rows: number[][]
  cols: number[][]
  boxes: number[][]
  units: number[][] // rows + cols + boxes
  peers: number[][]
  cellUnits: number[][] // indexes into units
  subgrids: number[][] // samurai: 5 lists of 81 cells (row-major); others: [all cells]
  box: number // 3 or 4
}

export const SYMBOLS = '123456789ABCDEFG'
export const symbol = (v: number) => (v ? SYMBOLS[v - 1] : '')
export function fromSymbol(ch: string, n: number): number {
  const v = SYMBOLS.indexOf(ch.toUpperCase()) + 1
  return v >= 1 && v <= n ? v : 0
}

const SAMURAI_AT: [number, number][] = [[0, 0], [0, 12], [6, 6], [12, 0], [12, 12]]
const memo: Partial<Record<Kind, Geometry>> = {}

export function geometry(kind: Kind): Geometry {
  if (memo[kind]) return memo[kind]!
  const side = kind === '16' ? 16 : 9, box = kind === '16' ? 4 : 3
  const origins: [number, number][] = kind === 'samurai' ? SAMURAI_AT : [[0, 0]]
  const width = kind === 'samurai' ? 21 : side
  const idx = new Map<number, number>() // layout r*width+c -> cell
  for (let r = 0; r < width; r++) for (let c = 0; c < width; c++)
    if (origins.some(([R, C]) => r >= R && r < R + side && c >= C && c < C + side)) idx.set(r * width + c, idx.size)
  const pos: [number, number][] = [...idx.keys()].map(k => [Math.floor(k / width), k % width])
  const at = (r: number, c: number) => idx.get(r * width + c)!
  const rows: number[][] = [], cols: number[][] = [], boxes: number[][] = [], seen = new Set<string>()
  const subgrids = origins.map(([R, C]) => {
    for (let i = 0; i < side; i++) {
      rows.push(Array.from({ length: side }, (_, j) => at(R + i, C + j)))
      cols.push(Array.from({ length: side }, (_, j) => at(R + j, C + i)))
    }
    for (let br = 0; br < side; br += box) for (let bc = 0; bc < side; bc += box) {
      const b: number[] = []
      for (let i = 0; i < box; i++) for (let j = 0; j < box; j++) b.push(at(R + br + i, C + bc + j))
      if (!seen.has(b.join())) { seen.add(b.join()); boxes.push(b) } // samurai corner boxes are shared with the centre grid
    }
    return Array.from({ length: side * side }, (_, k) => at(R + Math.floor(k / side), C + (k % side)))
  })
  const units = [...rows, ...cols, ...boxes]
  const cellUnits: number[][] = pos.map(() => [])
  units.forEach((u, i) => u.forEach(c => cellUnits[c].push(i)))
  const peers = pos.map((_, c) => [...new Set(cellUnits[c].flatMap(u => units[u]))].filter(x => x !== c))
  return (memo[kind] = { kind, n: side, count: pos.length, width, pos, rows, cols, boxes, units, peers, cellUnits, subgrids, box })
}

export function parse(g: Geometry, s: string): Int8Array {
  const grid = new Int8Array(g.count)
  for (let i = 0; i < g.count; i++) grid[i] = fromSymbol(s[i] ?? '.', g.n)
  return grid
}
export const format = (g: Geometry, grid: ArrayLike<number>) => Array.from({ length: g.count }, (_, i) => symbol(grid[i]) || '.').join('')

const bits = (m: number) => { let k = 0; while (m) { m &= m - 1; k++ } return k }

// Depth-first search on candidate bitmasks, always branching on the cell with the fewest candidates.
function search(g: Geometry, grid: Int8Array, limit: number, rnd?: () => number, maxNodes = Infinity): { count: number; first: Int8Array | null } {
  const full = (1 << g.n) - 1
  const used = new Int32Array(g.units.length)
  for (let u = 0; u < g.units.length; u++) for (const c of g.units[u]) if (grid[c]) {
    const b = 1 << (grid[c] - 1)
    if (used[u] & b) return { count: 0, first: null }
    used[u] |= b
  }
  const g2 = Int8Array.from(grid)
  let count = 0, first: Int8Array | null = null, nodes = 0
  const go = (): boolean => {
    if (++nodes > maxNodes) return true
    let best = -1, bestMask = 0, bestN = 99
    for (let c = 0; c < g.count; c++) if (!g2[c]) {
      let m = full
      for (const u of g.cellUnits[c]) m &= ~used[u]
      const k = bits(m)
      if (k < bestN) { best = c; bestMask = m; bestN = k; if (k <= 1) break }
    }
    if (best < 0) { count++; first ??= Int8Array.from(g2); return count >= limit }
    if (!bestN) return false
    const vals: number[] = []
    for (let v = 1; v <= g.n; v++) if (bestMask & (1 << (v - 1))) vals.push(v)
    if (rnd) for (let i = vals.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [vals[i], vals[j]] = [vals[j], vals[i]] }
    for (const v of vals) {
      const b = 1 << (v - 1)
      g2[best] = v
      for (const u of g.cellUnits[best]) used[u] |= b
      if (go()) return true
      for (const u of g.cellUnits[best]) used[u] &= ~b
      g2[best] = 0
    }
    return false
  }
  go()
  return { count: nodes > maxNodes ? -1 : count, first }
}

export const countSolutions = (g: Geometry, grid: Int8Array, limit = 2) => search(g, grid, limit).count
export const solve = (g: Geometry, grid: Int8Array) => search(g, grid, 1).first
/** Random complete grid; restarts when a fill attempt wanders too long (16x16 can dead-end). */
export function fullGrid(g: Geometry, rnd: () => number): Int8Array {
  for (;;) {
    const r = search(g, new Int8Array(g.count), 1, rnd, 20000)
    if (r.first) return r.first
  }
}

export function conflicts(g: Geometry, grid: ArrayLike<number>): Set<number> {
  const out = new Set<number>()
  for (const u of g.units) {
    const at = new Map<number, number>()
    for (const c of u) if (grid[c]) {
      const o = at.get(grid[c])
      if (o != null) { out.add(o); out.add(c) } else at.set(grid[c], c)
    }
  }
  return out
}
export const isSolved = (g: Geometry, grid: ArrayLike<number>) => Array.from({ length: g.count }, (_, i) => grid[i]).every(Boolean) && conflicts(g, grid).size === 0
