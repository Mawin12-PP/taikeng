// Sudoku coin rules, kept free of Next imports so node --test can run them.
import { geometry, parse, isSolved } from '../sudoku/core.ts'
import { parseKey, dailyAvailable, rewardKey, REWARD, MIN_SECONDS, HELP_COST, pickPuzzle, fileOf } from '../sudoku/catalog.ts'
import type { Wallet } from './guard'

type Fail = { ok: false; status: 400 | 402 | 409; error: string }

export function readPuzzle(key: string, readJson: (file: string) => unknown): string | null {
  const r = parseKey(key)
  if (!r) return null
  try { return pickPuzzle(r, readJson(fileOf(r))) } catch { return null }
}

export function startCheck(key: string, today: string): { ok: true } | Fail {
  const r = parseKey(key)
  return r?.daily && dailyAvailable(r.date, today) ? { ok: true } : { ok: false, status: 400, error: 'not a playable daily' }
}

export function claimCheck(i: { token: { k: string; t0: number; exp: number } | null; grid: string; now: number; puzzle: string | null }): { ok: true; reward: number } | Fail {
  const r = i.token && parseKey(i.token.k)
  if (!i.token || !r || !r.daily) return { ok: false, status: 400, error: 'invalid token' }
  if (i.now > i.token.exp) return { ok: false, status: 400, error: 'expired' }
  if (!i.puzzle) return { ok: false, status: 400, error: 'no puzzle' }
  const g = geometry(r.kind)
  if (typeof i.grid !== 'string' || i.grid.length !== g.count) return { ok: false, status: 400, error: 'bad grid' }
  const p = parse(g, i.puzzle), grid = parse(g, i.grid)
  if (!p.every((v, c) => !v || v === grid[c]) || !isSolved(g, grid)) return { ok: false, status: 400, error: 'not solved' }
  const rk = rewardKey(r)
  if (i.now - i.token.t0 < MIN_SECONDS[rk] * 1000) return { ok: false, status: 400, error: 'finished too fast' }
  return { ok: true, reward: REWARD[rk] }
}

export function addCoins(w: Wallet, reward: number, today: string, cap: number): { wallet: Wallet; gained: number } {
  const e = w.ed === today ? w.e : 0
  const gained = Math.max(0, Math.min(reward, cap - e))
  return { wallet: { ...w, ed: today, e: e + gained, b: w.b + gained, t: w.t + gained }, gained }
}

export function spendHelp(w: Wallet, kind: string): { ok: true; wallet: Wallet; cost: number } | (Fail & { need?: number }) {
  if (kind !== 'check' && kind !== 'reveal') return { ok: false, status: 400, error: 'bad helper' }
  const cost = HELP_COST[kind]
  if (w.b < cost) return { ok: false, status: 402, error: 'not enough coins', need: cost - w.b }
  return { ok: true, wallet: { ...w, b: w.b - cost }, cost }
}
