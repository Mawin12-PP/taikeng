'use client'
import { useEffect, useState, useCallback } from 'react'

import type { TapStyle } from './audio'

type Wallet = { balance: number; total: number }
type Recent = { game: string; at: number; score?: number; max?: number }
type Best = Record<string, number>
/** 'bright' is the default C4 palette, 'soft' the calmer one (นุ่มตา) */
export type ColorTheme = 'bright' | 'soft'

function read<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key)
    return v ? (JSON.parse(v) as T) : fallback
  } catch {
    return fallback
  }
}
function write(key: string, v: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(v))
    window.dispatchEvent(new Event('tk-store'))
  } catch {}
}

export function useStore<T>(key: string, fallback: T): [T, (v: T) => void] {
  const [val, setVal] = useState<T>(fallback)
  useEffect(() => {
    const sync = () => setVal(read(key, fallback))
    sync()
    window.addEventListener('tk-store', sync)
    window.addEventListener('storage', sync)
    return () => {
      window.removeEventListener('tk-store', sync)
      window.removeEventListener('storage', sync)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])
  const set = useCallback((v: T) => write(key, v), [key])
  return [val, set]
}

export function walletChanged() {
  try { window.dispatchEvent(new Event('tk-wallet')) } catch {}
}
// The wallet is kept by the server in a signed cookie, so it cannot be edited from the browser.
export function useWallet(): [Wallet, () => void] {
  const [w, setW] = useState<Wallet>({ balance: 0, total: 0 })
  const refresh = useCallback(() => {
    fetch('/api/wallet', { cache: 'no-store' }).then(r => r.json()).then(setW).catch(() => {})
  }, [])
  useEffect(() => {
    refresh()
    window.addEventListener('tk-wallet', refresh)
    return () => window.removeEventListener('tk-wallet', refresh)
  }, [refresh])
  return [w, refresh]
}
export const useRecents = () => useStore<Recent[]>('tk.recent', [])
export const useBest = () => useStore<Best>('tk.best', {})
export const useSettings = () =>
  useStore<{ sound: boolean; haptics: boolean; reduce: boolean; tapStyle?: TapStyle; theme?: ColorTheme }>('tk.settings', { sound: true, haptics: true, reduce: false, tapStyle: 'click', theme: 'bright' })

export function pushRecent(game: string) {
  const r = read<Recent[]>('tk.recent', []).filter(x => x.game !== game)
  write('tk.recent', [{ game, at: Date.now() }, ...r].slice(0, 8))
}
export function saveBest(game: string, score: number) {
  const b = read<Best>('tk.best', {})
  if (score > (b[game] ?? -1)) write('tk.best', { ...b, [game]: score })
}
export function readSetup(game: string) {
  return read<any>('tk.setup.' + game, null)
}
export function saveSetup(game: string, v: any) {
  write('tk.setup.' + game, v)
}

/* Play statistics, kept on this device only */
export type Stats = { plays: number; correct: number; questions: number; ms: number; score: number; max: number; perfect: number; byGame: Record<string, number>; days: string[] }
export const EMPTY_STATS: Stats = { plays: 0, correct: 0, questions: 0, ms: 0, score: 0, max: 0, perfect: 0, byGame: {}, days: [] }
export const useStats = () => useStore<Stats>('tk.stats', EMPTY_STATS)

const dayKey = (t: number) => { const d = new Date(t); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0') }
export function recordMatch(m: { game: string; score: number; max: number; correct: number; total: number; ms: number }) {
  const s = { ...EMPTY_STATS, ...read<Stats>('tk.stats', EMPTY_STATS) }
  const today = dayKey(Date.now())
  write('tk.stats', {
    plays: s.plays + 1, correct: s.correct + m.correct, questions: s.questions + m.total, ms: s.ms + m.ms,
    score: s.score + m.score, max: s.max + m.max, perfect: s.perfect + (m.correct === m.total && m.total > 0 ? 1 : 0),
    byGame: { ...s.byGame, [m.game]: (s.byGame[m.game] ?? 0) + 1 },
    days: [...s.days.filter(d => d !== today), today].slice(-60),
  })
  const r = read<Recent[]>('tk.recent', []).map(x => (x.game === m.game ? { ...x, score: m.score, max: m.max } : x))
  write('tk.recent', r)
}
/** consecutive days played, counting back from today (or yesterday) */
export function streakOf(days: string[]) {
  const set = new Set(days)
  const d = new Date()
  if (!set.has(dayKey(d.getTime()))) d.setDate(d.getDate() - 1)
  let n = 0
  while (set.has(dayKey(d.getTime()))) { n++; d.setDate(d.getDate() - 1) }
  return n
}
