'use client'
import { useEffect, useState, useCallback } from 'react'

type Wallet = { balance: number; total: number }
type Recent = { game: string; at: number }
type Best = Record<string, number>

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
    window.dispatchEvent(new Event('ll-store'))
  } catch {}
}

export function useStore<T>(key: string, fallback: T): [T, (v: T) => void] {
  const [val, setVal] = useState<T>(fallback)
  useEffect(() => {
    const sync = () => setVal(read(key, fallback))
    sync()
    window.addEventListener('ll-store', sync)
    window.addEventListener('storage', sync)
    return () => {
      window.removeEventListener('ll-store', sync)
      window.removeEventListener('storage', sync)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])
  const set = useCallback((v: T) => write(key, v), [key])
  return [val, set]
}

export function walletChanged() {
  try { window.dispatchEvent(new Event('ll-wallet')) } catch {}
}
// The wallet is kept by the server in a signed cookie, so it cannot be edited from the browser.
export function useWallet(): [Wallet, () => void] {
  const [w, setW] = useState<Wallet>({ balance: 0, total: 0 })
  const refresh = useCallback(() => {
    fetch('/api/wallet', { cache: 'no-store' }).then(r => r.json()).then(setW).catch(() => {})
  }, [])
  useEffect(() => {
    refresh()
    window.addEventListener('ll-wallet', refresh)
    return () => window.removeEventListener('ll-wallet', refresh)
  }, [refresh])
  return [w, refresh]
}
export const useRecents = () => useStore<Recent[]>('ll.recent', [])
export const useBest = () => useStore<Best>('ll.best', {})
export const useDaily = () => useStore<{ day: string; score: number } | null>('ll.daily', null)
export const useSettings = () =>
  useStore<{ sound: boolean; haptics: boolean; reduce: boolean }>('ll.settings', { sound: true, haptics: true, reduce: false })

export function pushRecent(game: string) {
  const r = read<Recent[]>('ll.recent', []).filter(x => x.game !== game)
  write('ll.recent', [{ game, at: Date.now() }, ...r].slice(0, 8))
}
export function saveBest(game: string, score: number) {
  const b = read<Best>('ll.best', {})
  if (score > (b[game] ?? -1)) write('ll.best', { ...b, [game]: score })
}
export function saveDaily(day: string, score: number) {
  write('ll.daily', { day, score })
}
export function readDaily() {
  return read<{ day: string; score: number } | null>('ll.daily', null)
}
export function readSetup(game: string) {
  return read<any>('ll.setup.' + game, null)
}
export function saveSetup(game: string, v: any) {
  write('ll.setup.' + game, v)
}
