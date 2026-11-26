// Kitchen game simulation: pure TypeScript, no DOM and no three.js, so it can be checked headless
// (scripts/kitchen-check.mjs). The shared screen runs this alone; phones only send joystick + buttons.
// Only erasable TS syntax here (no enums) so Node can run the file directly.

/* ---------- map: one char per cell. '.' kitchen floor, ',' dining floor, everything else is solid ---------- */
export const MAP = [
  '##################',
  '#EKRP....#,,,,,,,#',
  '#........#,T,,,,,#',
  '#.........,,,,,,,#',
  '#...CC....,T,,,,,#',
  '#.........,,,,,,,#',
  '#........#,T,,,,,#',
  '#........#,,,,,,,#',
  '#.BFFSXC.#,T,,,,,#',
]
export const W = MAP[0].length
export const H = MAP.length
// E egg crate, K chicken crate, R rice crate, P plate stack, C counter, B chopping board,
// F stove, S sink, X trash, T table (customer sits on its east side)

export const DAY_S = 120
export const COOK_S = 4, CHOP_S = 2, WASH_S = 3, EAT_S = 6
export const MAX_STRIKES = 3
export const goalFor = (day: number) => 20 + 20 * day // money needed to pass a day
export const DISH_NAME = { egg: 'ข้าวไข่ดาว', chicken: 'กะเพราไก่' } as const
export type Dish = keyof typeof DISH_NAME

/* ---------- items ---------- */
// s: 0 raw, 1 chopped, 2 cooked, 3 burnt (rice is always 2). A plate carries up to 2 items in c.
export type Item = { k: 'egg' | 'chicken' | 'rice' | 'plate'; s: number; c: Item[]; dirty: boolean }
const mk = (k: Item['k'], s = 0): Item => ({ k, s, c: [], dirty: false })

const NAME: Record<string, string[]> = { egg: ['ไข่ดิบ', '', 'ไข่สุก', 'ไข่ไหม้'], chicken: ['ไก่ดิบ', 'ไก่หั่น', 'ไก่สุก', 'ไก่ไหม้'], rice: ['', '', 'ข้าว', ''] }
export function itemLabel(it: Item | null): string {
  if (!it) return 'มือว่าง'
  if (it.k !== 'plate') return NAME[it.k][it.s]
  if (it.dirty) return 'จานสกปรก'
  return it.c.length ? 'จาน: ' + it.c.map(itemLabel).join(' + ') : 'จานเปล่า'
}

const solid = (ch: string) => ch !== '.' && ch !== ','
const isStation = (ch: string) => 'EKRPCBFSXT'.includes(ch)

function combine(plate: Item, ing: Item) {
  if (plate.dirty || plate.c.length >= 2 || ing.k === 'plate') return false
  if (ing.k === 'rice') return !plate.c.some(x => x.k === 'rice')
  return ing.s === 2 && !plate.c.some(x => x.k !== 'rice')
}
const dishOf = (plate: Item): Dish | null => {
  const other = plate.c.find(x => x.k !== 'rice')
  return !plate.dirty && other && plate.c.some(x => x.k === 'rice') ? (other.k as Dish) : null
}
function accepts(ch: string, h: Item) {
  if (ch === 'C' || ch === 'B') return true
  if (ch === 'F') return (h.k === 'egg' && h.s === 0) || (h.k === 'chicken' && h.s === 1)
  if (ch === 'S') return h.k === 'plate' && h.dirty
  if (ch === 'T') return h.k === 'plate'
  return false
}

/* ---------- state ---------- */
export type Cell = { ch: string; item: Item | null; t: number } // t: seconds of progress (cook, chop, wash)
export type Player = {
  id: string; color: string; x: number; y: number; fx: number; fy: number
  ax: number; ay: number; last: number // latest joystick and when it arrived (game clock)
  name: string; hold: Item | null; act: boolean; grab: boolean
  target: number; moving: boolean; working: boolean
}
export type Customer = {
  id: number; table: number; x: number; y: number; sx: number; sy: number
  st: 'walk' | 'wait' | 'eat' | 'leave'; dish: Dish; patience: number; max: number; t: number; angry: boolean
}
export type Game = {
  cells: Cell[]; players: Map<string, Player>; customers: Customer[]
  phase: 'lobby' | 'day' | 'summary' | 'over'
  day: number; timeLeft: number; earned: number; strikes: number; plates: number
  spawnIn: number; nextCid: number; clock: number; reason: string
}

const freshCells = (): Cell[] => MAP.flatMap(r => [...r].map(ch => ({ ch, item: null, t: 0 })))

export function newGame(): Game {
  return { cells: freshCells(), players: new Map(), customers: [], phase: 'lobby', day: 1, timeLeft: DAY_S, earned: 0, strikes: 0, plates: 4, spawnIn: 0, nextCid: 1, clock: 0, reason: '' }
}

export function addPlayer(g: Game, id: string, color: string): Player {
  let p = g.players.get(id)
  if (!p) {
    const n = g.players.size
    p = { id, color, name: id === 'kb' ? 'คีย์บอร์ด' : 'ผู้เล่น ' + (n + 1), x: 3.5 + (n % 4) * 1.2, y: 3.5 + Math.floor(n / 4), fx: 0, fy: 1, ax: 0, ay: 0, last: g.clock, hold: null, act: false, grab: false, target: -1, moving: false, working: false }
    g.players.set(id, p)
  }
  return p
}
export function setInput(g: Game, id: string, vx: number, vy: number) {
  const p = g.players.get(id)
  if (p) { p.ax = vx; p.ay = vy; p.last = g.clock }
}
export function padEvent(g: Game, id: string, ev: { t?: string; down?: boolean }) {
  const p = g.players.get(id)
  if (!p) return
  p.last = g.clock
  if (ev?.t === 'grab') p.grab = true
  else if (ev?.t === 'act') p.act = !!ev.down
}

export function startDay(g: Game) {
  g.cells = freshCells()
  g.customers = []
  g.players.forEach(p => { p.hold = null; p.act = false; p.grab = false })
  Object.assign(g, { phase: 'day', timeLeft: DAY_S, earned: 0, strikes: 0, plates: 4, spawnIn: 2, reason: '' })
}
/** summary -> next day, over -> back to day 1 */
export function advance(g: Game) {
  if (g.phase === 'summary') g.day++
  else if (g.phase === 'over') g.day = 1
  else return
  startDay(g)
}

/* ---------- one step ---------- */
const SPEED = 3.6, RADIUS = 0.3

function pushOut(g: Game, p: Player) {
  const cx = Math.floor(p.x), cy = Math.floor(p.y)
  for (let y = cy - 1; y <= cy + 1; y++) for (let x = cx - 1; x <= cx + 1; x++) {
    const outside = x < 0 || y < 0 || x >= W || y >= H // the bottom row has no wall: the map edge itself blocks
    if (!outside && !solid(g.cells[y * W + x].ch)) continue
    const nx = Math.max(x, Math.min(x + 1, p.x)), ny = Math.max(y, Math.min(y + 1, p.y))
    const dx = p.x - nx, dy = p.y - ny, d = Math.hypot(dx, dy)
    if (d >= RADIUS) continue
    if (d > 1e-6) { p.x += dx / d * (RADIUS - d); p.y += dy / d * (RADIUS - d) }
    else { p.x = x + 0.5 + (p.x < x + 0.5 ? -0.8 : 0.8); } // centre inside a solid cell: should not happen, get out
  }
}

function grab(g: Game, p: Player) {
  if (p.target < 0) return
  const c = g.cells[p.target], h = p.hold
  if ('EKR'.includes(c.ch)) { if (!h) p.hold = c.ch === 'E' ? mk('egg') : c.ch === 'K' ? mk('chicken') : mk('rice', 2); return }
  if (c.ch === 'P') {
    if (!h && g.plates > 0) { g.plates--; p.hold = mk('plate') }
    else if (h && h.k === 'plate' && !h.dirty && !h.c.length) { g.plates++; p.hold = null }
    return
  }
  if (c.ch === 'X') { if (h) { if (h.k === 'plate') h.c = []; else p.hold = null } return }
  const it = c.item
  if (!h) { if (it) { p.hold = it; c.item = null; c.t = 0 } return }
  if (it) {
    if (h.k === 'plate' && combine(h, it)) { h.c.push(it); c.item = null; c.t = 0 } // pick the food up onto my plate
    else if (it.k === 'plate' && c.ch !== 'S' && combine(it, h)) { it.c.push(h); p.hold = null } // put my food on the plate there
    return
  }
  if (accepts(c.ch, h)) { c.item = h; p.hold = null; c.t = 0 }
}

export function step(g: Game, dt: number) {
  g.clock += dt

  // players: move, aim, grab, act
  g.players.forEach(p => {
    const stale = g.clock - p.last > 0.5 // no input for 500 ms: stop, never keep walking on a dead link
    let vx = stale ? 0 : p.ax, vy = stale ? 0 : p.ay
    if (stale) p.act = false
    const m = Math.hypot(vx, vy)
    if (m > 1) { vx /= m; vy /= m }
    p.moving = m > 0.12
    if (p.moving) { p.x += vx * SPEED * dt; p.y += vy * SPEED * dt; const f = Math.hypot(vx, vy); p.fx = vx / f; p.fy = vy / f }
    pushOut(g, p); pushOut(g, p)
    const tx = Math.floor(p.x + p.fx * 0.7), ty = Math.floor(p.y + p.fy * 0.7)
    p.target = tx >= 0 && ty >= 0 && tx < W && ty < H && isStation(g.cells[ty * W + tx].ch) ? ty * W + tx : -1
    if (p.grab) { p.grab = false; grab(g, p) }
    p.working = false
    if (p.act && p.target >= 0) {
      const c = g.cells[p.target], it = c.item
      if (c.ch === 'B' && it && it.k === 'chicken' && it.s === 0) {
        p.working = true; c.t += dt
        if (c.t >= CHOP_S) { it.s = 1; c.t = 0 }
      } else if (c.ch === 'S' && it && it.k === 'plate' && it.dirty) {
        p.working = true; c.t += dt
        if (c.t >= WASH_S) { c.item = null; c.t = 0; g.plates++ }
      }
    }
  })

  // stoves cook by themselves, then burn if left
  for (const c of g.cells) {
    if (c.ch !== 'F' || !c.item || c.item.s >= 3) continue
    c.t += dt
    if (c.t >= COOK_S) { c.t = 0; c.item.s = c.item.s < 2 ? 2 : 3 }
  }

  if (g.phase !== 'day') return
  g.timeLeft -= dt

  // customers
  if (g.timeLeft > 0 && (g.spawnIn -= dt) <= 0) {
    g.spawnIn = Math.max(6, 15 - g.day * 1.5) + Math.random() * 4
    const busy = new Set(g.customers.filter(c => c.st !== 'leave').map(c => c.table))
    const free = g.cells.map((c, i) => (c.ch === 'T' && !c.item && !busy.has(i) ? i : -1)).filter(i => i >= 0)
    if (free.length) {
      const table = free[Math.floor(Math.random() * free.length)]
      const sy = Math.floor(table / W) + 0.5, sx = (table % W) + 1.5
      const menu: Dish[] = g.day === 1 ? ['egg'] : ['egg', 'chicken']
      const max = Math.max(30, 50 - g.day * 3)
      g.customers.push({ id: g.nextCid++, table, x: W - 1.5, y: sy, sx, sy, st: 'walk', dish: menu[Math.floor(Math.random() * menu.length)], patience: max, max, t: 0, angry: false })
    }
  }
  for (const k of g.customers) {
    if (k.st === 'walk') {
      k.x -= 2 * dt
      if (k.x <= k.sx) { k.x = k.sx; k.st = 'wait' }
    } else if (k.st === 'wait') {
      k.patience -= dt
      const it = g.cells[k.table].item
      if (it && it.k === 'plate' && dishOf(it) === k.dish) { // served the right dish
        g.earned += 10 + Math.round(10 * Math.max(0, k.patience) / k.max)
        it.c = []; it.dirty = true; k.st = 'eat'; k.t = EAT_S
      } else if (k.patience <= 0) { k.st = 'leave'; k.angry = true; g.strikes++ }
    } else if (k.st === 'eat') {
      if ((k.t -= dt) <= 0) k.st = 'leave'
    } else {
      k.x += 2.5 * dt
    }
  }
  g.customers = g.customers.filter(k => k.st !== 'leave' || k.x < W - 1.5)

  if (g.strikes >= MAX_STRIKES) { g.phase = 'over'; g.reason = 'ลูกค้าโกรธครบ ' + MAX_STRIKES + ' คน' }
  else if (g.timeLeft <= 0) {
    const pass = g.earned >= goalFor(g.day)
    g.phase = pass ? 'summary' : 'over'
    g.reason = pass ? '' : 'ทำเงินไม่ถึงเป้า'
  }
}

/** 0..1 progress shown above a station, or -1 for none; burning means a cooked item is about to burn */
export function progress(c: Cell): { v: number; burn: boolean } | null {
  const it = c.item
  if (!it) return null
  if (c.ch === 'F' && it.s < 3) return c.t > 0 || it.s === 2 ? { v: c.t / COOK_S, burn: it.s === 2 } : { v: 0, burn: false }
  if (c.t <= 0) return null
  if (c.ch === 'B' && it.k === 'chicken' && it.s === 0) return { v: c.t / CHOP_S, burn: false }
  if (c.ch === 'S' && it.k === 'plate' && it.dirty) return { v: c.t / WASH_S, burn: false }
  return null
}
