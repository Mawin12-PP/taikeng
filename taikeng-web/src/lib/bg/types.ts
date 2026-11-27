// Board game engine contract. The host (shared screen) owns the real state; phones send actions.
// Game logic is plain data + functions so the host can save it in localStorage and resume.

export type P = { id: string; name: string }

export type Ctx = {
  now: number
  players: P[]
  rnd: () => number
}

/** words etc. loaded by the host before setup */
export type GameData = { words: string[]; sets?: Record<string, string[]> }

export type OptionDef =
  | { key: string; label: string; type: 'bool'; def: boolean | ((n: number) => boolean); hint?: string; when?: (n: number) => boolean }
  | { key: string; label: string; type: 'num'; def: number | ((n: number) => number); min: number; max: number; step?: number; hint?: string }
  | { key: string; label: string; type: 'pick'; def: string; choices: { v: string; label: string }[]; hint?: string }

export interface GameLogic<S = any> {
  id: string
  title: string
  icon: string
  min: number
  max: number
  blurb: string
  options?: OptionDef[]
  /** problem with this player count / options, shown on the host before start */
  check?: (n: number, opts: Record<string, any>) => string | null
  setup: (players: P[], opts: Record<string, any>, data: GameData, ctx: Ctx) => S
  /** mutate s in place; return a Thai error string to reject the action. by is a player id or 'host' */
  act: (s: S, by: string, a: any, ctx: Ctx) => void | string
  /** time based changes; return true when something changed */
  tick?: (s: S, ctx: Ctx) => boolean
  pub: (s: S, ctx: Ctx) => any
  priv: (s: S, pid: string, ctx: Ctx) => any
}

export const HOST = 'host'

/* ---------- small helpers shared by games ---------- */
export function shuffled<T>(arr: T[], rnd: () => number): T[] {
  const a = arr.slice()
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}
export const pickOne = <T,>(arr: T[], rnd: () => number) => arr[Math.floor(rnd() * arr.length)]
export const nameOf = (ctx: Ctx, id: string) => ctx.players.find(p => p.id === id)?.name ?? '?'
export const idx = (ctx: Ctx, id: string) => ctx.players.findIndex(p => p.id === id)

/** tally of votes {voter: target}; returns targets with the highest count */
export function topVoted(votes: Record<string, string | null>, weight: (voter: string) => number = () => 1) {
  const c: Record<string, number> = {}
  for (const [v, t] of Object.entries(votes)) if (t) c[t] = (c[t] ?? 0) + weight(v)
  const max = Math.max(0, ...Object.values(c))
  return { counts: c, max, top: Object.keys(c).filter(k => c[k] === max && max > 0) }
}
