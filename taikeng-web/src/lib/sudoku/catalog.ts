// Puzzle keys, prices, rewards and where each puzzle lives in public/data/sudoku.
import type { Kind } from './core.ts'
import type { Level } from './gen.ts'

export const START = '2026-11-01'
export const DAYS = 730
export const POOL = { '9': 500, '16': 300, samurai: 300 } as const // per level for 9x9
export const HELP_COST = { check: 3, reveal: 5 } as const
export type HelpKind = keyof typeof HELP_COST
export const REWARD = { '9e': 5, '9m': 10, '9h': 15, '16': 20, samurai: 25 } as const
export const MIN_SECONDS = { '9e': 60, '9m': 120, '9h': 180, '16': 300, samurai: 300 } as const
export const KIND_TH: Record<Kind, string> = { '9': '9×9', '16': '16×16', samurai: 'ซามูไร' }
export const LEVEL_TH: Record<Level, string> = { e: 'ง่าย', m: 'กลาง', h: 'ยาก' }

export type Ref =
  | { daily: true; kind: Kind; date: string; level: Level }
  | { daily: false; kind: Kind; level: Level; index: number }

const DAY = 86_400_000
const addDays = (date: string, n: number) => new Date(Date.parse(date + 'T00:00:00Z') + n * DAY).toISOString().slice(0, 10)
export const lastDay = () => addDays(START, DAYS - 1)
export const todayBkk = (now = new Date()) => new Date(now.getTime() + 7 * 3600_000).toISOString().slice(0, 10)
export const dailyAvailable = (date: string, today: string) => date >= START && date <= today && date <= lastDay()
export const isKind = (k: string): k is Kind => k === '9' || k === '16' || k === 'samurai'
const isLevel = (l: string): l is Level => l === 'e' || l === 'm' || l === 'h'
const isDate = (d: string) => /^\d{4}-\d{2}-\d{2}$/.test(d) && !isNaN(Date.parse(d)) && addDays(d, 0) === d

export function keyOf(r: Ref): string {
  const lv = r.kind === '9' ? ':' + r.level : ''
  return r.daily ? `d:${r.kind}:${r.date}${lv}` : `f:${r.kind}${lv}:${r.index}`
}
export function parseKey(k: string): Ref | null {
  const p = String(k).split(':')
  const kind = p[1]
  if (!isKind(kind)) return null
  const nine = kind === '9'
  if (p[0] === 'd' && p.length === (nine ? 4 : 3) && isDate(p[2]) && (!nine || isLevel(p[3]))) return { daily: true, kind, date: p[2], level: nine ? (p[3] as Level) : 'm' }
  if (p[0] === 'f' && p.length === (nine ? 4 : 3)) {
    const level = nine ? p[2] : 'm', index = Number(p[p.length - 1])
    if (isLevel(level) && /^\d+$/.test(p[p.length - 1]) && index < POOL[kind]) return { daily: false, kind, level, index }
  }
  return null
}
export const rewardKey = (r: Ref): keyof typeof REWARD => (r.kind === '9' ? (('9' + r.level) as '9e') : r.kind)

export const dailyFile = (kind: Kind, date: string) => `daily-${kind}-${date.slice(0, 7)}.json`
export const poolFile = (kind: Kind) => `pool-${kind}.json`
export const fileOf = (r: Ref) => (r.daily ? dailyFile(r.kind, r.date) : poolFile(r.kind))

export function pickPuzzle(r: Ref, file: any): string | null {
  const v = r.daily ? file?.[r.date] : file
  const x = r.kind === '9' ? v?.[r.level] : v
  const s = r.daily ? x : x?.[r.index]
  return typeof s === 'string' ? s : null
}

export async function fetchPuzzle(r: Ref): Promise<string | null> {
  try {
    const res = await fetch('/data/sudoku/' + fileOf(r))
    return res.ok ? pickPuzzle(r, await res.json()) : null
  } catch { return null }
}

const mmss = (s: number) => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0')
export { mmss }
export function shareText(r: Ref, seconds: number, helps: { check: number; reveal: number }): string {
  const when = r.daily ? ' ' + new Date(r.date + 'T00:00:00Z').toLocaleDateString('th-TH', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }) : ' เล่นไม่จำกัด'
  const used = helps.check + helps.reveal
  return `ทายเก่ง Sudoku ${KIND_TH[r.kind]}${r.kind === '9' ? ' ' + LEVEL_TH[r.level] : ''}${when} · ${mmss(seconds)} · ${used ? `ใช้ตัวช่วย ${used} ครั้ง` : 'ไม่ใช้ตัวช่วย'}`
}
