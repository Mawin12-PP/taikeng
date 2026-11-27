// Pure game state for one puzzle: values, notes, undo, timer and helper results.
import { parse, isSolved, type Geometry } from './core.ts'

export type Snapshot = { values: number[]; notes: number[] }
export type PlayState = {
  key: string
  values: number[]
  given: boolean[]
  revealed: boolean[]
  notes: number[] // bitmask per cell, bit v-1
  history: Snapshot[]
  selected: number | null
  noteMode: boolean
  elapsed: number
  helps: { check: number; reveal: number }
  marked: number[] // flagged wrong by the last check, cleared when that cell changes
  done: boolean
  wrongFull: boolean
}
export type Action =
  | { t: 'select'; cell: number | null }
  | { t: 'digit'; v: number }
  | { t: 'erase' }
  | { t: 'undo' }
  | { t: 'toggleNotes' }
  | { t: 'tick'; dt: number }
  | { t: 'check'; wrong: number[] }
  | { t: 'reveal'; cell: number; v: number }

const HISTORY = 500

export function newPlay(key: string, g: Geometry, puzzle: string): PlayState {
  const values = Array.from(parse(g, puzzle))
  return {
    key, values, given: values.map(Boolean), revealed: values.map(() => false), notes: values.map(() => 0), history: [],
    selected: null, noteMode: false, elapsed: 0, helps: { check: 0, reveal: 0 }, marked: [], done: false, wrongFull: false,
  }
}

const locked = (s: PlayState, c: number) => s.given[c] || s.revealed[c]

function commit(g: Geometry, solution: ArrayLike<number>, s: PlayState, values: number[], notes: number[], changed: number[]): PlayState {
  const history = [...s.history, { values: s.values, notes: s.notes }].slice(-HISTORY)
  return finish(g, solution, { ...s, values, notes, history, marked: s.marked.filter(c => !changed.includes(c)) })
}
function finish(g: Geometry, solution: ArrayLike<number>, s: PlayState): PlayState {
  const full = s.values.every(Boolean)
  const done = full && isSolved(g, s.values) && s.values.every((v, i) => v === solution[i])
  return { ...s, done, wrongFull: full && !done }
}

export function reduce(g: Geometry, solution: ArrayLike<number>, s: PlayState, a: Action): PlayState {
  if (s.done && a.t !== 'select') return s
  const c = s.selected
  switch (a.t) {
    case 'select': return { ...s, selected: a.cell }
    case 'toggleNotes': return { ...s, noteMode: !s.noteMode }
    case 'tick': return { ...s, elapsed: s.elapsed + a.dt }
    case 'digit': {
      if (c == null || locked(s, c) || a.v < 1 || a.v > g.n) return s
      const bit = 1 << (a.v - 1)
      if (s.noteMode) {
        if (s.values[c]) return s
        const notes = [...s.notes]; notes[c] ^= bit
        return commit(g, solution, s, s.values, notes, [])
      }
      const values = [...s.values], notes = [...s.notes]
      values[c] = values[c] === a.v ? 0 : a.v
      if (values[c]) { notes[c] = 0; for (const p of g.peers[c]) notes[p] &= ~bit }
      return commit(g, solution, s, values, notes, [c])
    }
    case 'erase': {
      if (c == null || locked(s, c) || (!s.values[c] && !s.notes[c])) return s
      const values = [...s.values], notes = [...s.notes]
      values[c] = 0; notes[c] = 0
      return commit(g, solution, s, values, notes, [c])
    }
    case 'undo': {
      const last = s.history[s.history.length - 1]
      if (!last) return s
      // revealed cells were paid for, so undo keeps them
      const values = last.values.map((v, i) => (s.revealed[i] ? s.values[i] : v))
      return finish(g, solution, { ...s, values, notes: last.notes, history: s.history.slice(0, -1), marked: [] })
    }
    case 'check': return { ...s, marked: a.wrong, helps: { ...s.helps, check: s.helps.check + 1 } }
    case 'reveal': {
      const values = [...s.values], notes = [...s.notes], revealed = [...s.revealed]
      values[a.cell] = a.v; notes[a.cell] = 0; revealed[a.cell] = true
      for (const p of g.peers[a.cell]) notes[p] &= ~(1 << (a.v - 1))
      return finish(g, solution, { ...s, values, notes, revealed, selected: a.cell, helps: { ...s.helps, reveal: s.helps.reveal + 1 }, marked: s.marked.filter(x => x !== a.cell) })
    }
  }
}

export function digitDone(solution: ArrayLike<number>, s: PlayState, v: number): boolean {
  let want = 0, have = 0
  for (let i = 0; i < s.values.length; i++) { if (solution[i] === v) want++; if (s.values[i] === v) have++ }
  return have >= want
}
export function revealTarget(s: PlayState, rnd: () => number = Math.random): number | null {
  const c = s.selected
  if (c != null && !s.values[c]) return c
  const empty = s.values.flatMap((v, i) => (v ? [] : [i]))
  return empty.length ? empty[Math.floor(rnd() * empty.length)] : null
}
export const wrongCells = (s: PlayState, solution: ArrayLike<number>) => s.values.flatMap((v, i) => (v && v !== solution[i] ? [i] : []))
