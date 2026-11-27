// Local save (one localStorage key) and the daily streak.
import type { PlayState } from './play.ts'
import { parseKey } from './catalog.ts'

export type Result = { key: string; finishedOn: string; seconds: number; helps: { check: number; reveal: number }; coins: number }
export type Saved = PlayState & { token?: string }
export type SaveAll = { v: 1; playing: Record<string, Saved>; results: Record<string, Result> }
export const STORE_KEY = 'tk.sudoku.v1'
const empty = (): SaveAll => ({ v: 1, playing: {}, results: {} })
const local = () => { try { return globalThis.localStorage ?? null } catch { return null } }

export function loadAll(storage: Storage | null = local()): SaveAll {
  try {
    const d = JSON.parse(storage?.getItem(STORE_KEY) ?? 'null')
    return d?.v === 1 && d.playing && d.results ? d : empty()
  } catch { return empty() }
}
export function saveAll(data: SaveAll, storage: Storage | null = local()): boolean {
  try { storage?.setItem(STORE_KEY, JSON.stringify(data)); return !!storage } catch { return false }
}

const dateOf = (key: string) => { const r = parseKey(key); return r?.daily ? r.date : null }
/** Dates whose daily was finished on that same Bangkok day. */
const onTime = (results: Record<string, Result>) => new Set(Object.values(results).flatMap(r => (dateOf(r.key) === r.finishedOn ? [r.finishedOn] : [])))
export const playedDays = (results: Record<string, Result>) => new Set(Object.values(results).flatMap(r => dateOf(r.key) ?? []))

export function streak(results: Record<string, Result>, today: string): number {
  const days = onTime(results)
  const back = (d: string) => new Date(Date.parse(d + 'T00:00:00Z') - 86_400_000).toISOString().slice(0, 10)
  let d = days.has(today) ? today : back(today), n = 0
  while (days.has(d)) { n++; d = back(d) }
  return n
}
