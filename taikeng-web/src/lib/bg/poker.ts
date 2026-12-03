// Texas Hold'em chip & table companion (physical cards, digital chips, dynamic seating).
import { HOST, nameOf, type Ctx, type GameLogic } from './types.ts'

export type SeatStatus = 'active' | 'folded' | 'allin' | 'sitout' | 'busted'

export type Seat = {
  id: string
  stack: number
  buyIn: number
  status: SeatStatus
  bet: number
  totalBet: number
  acted: boolean
  lastAction?: string
  waitNextHand?: boolean
  sitoutNextHand?: boolean
}

export type CashedOut = {
  id: string
  name: string
  stack: number
  buyIn: number
}

export type Pot = {
  amount: number
  eligible: string[]
  winners?: string[]
}

export type Street = 'preflop' | 'flop' | 'turn' | 'river'
export type PokerPhase = 'between' | Street | 'showdown' | 'end'

export type HandAward = { id: string; amount: number }
export type HandResult = { handNo: number; type: 'fold' | 'showdown'; awards: HandAward[] }

export type PokerSnap = Omit<PokerState, 'history'>

export type PokerState = {
  seats: Seat[]
  cashedOut: CashedOut[]
  knownIds: string[]
  defaultStack: number
  sb: number
  bb: number
  ante: number
  nextSb: number
  nextBb: number
  nextAnte: number
  blindMin: number
  blindLevel: number
  blindNextAt: number
  handNo: number
  phase: PokerPhase
  dealerId: string
  sbId: string | null
  bbId: string | null
  turnId: string | null
  currentBet: number
  minRaise: number
  pots: Pot[]
  deadBets: number[]
  lastResult: HandResult | null
  log: string[]
  history: PokerSnap[]
}

export const STREET_LABEL: Record<PokerPhase, string> = {
  between: 'พักระหว่างตา',
  preflop: 'Pre-Flop · แจกไพ่คนละ 2 ใบ',
  flop: 'Flop · เปิดไพ่กองกลาง 3 ใบ',
  turn: 'Turn · เปิดไพ่กองกลางใบที่ 4',
  river: 'River · เปิดไพ่กองกลางใบที่ 5',
  showdown: 'Showdown · เปิดไพ่ตัดสินผู้ชนะ',
  end: 'จบวงโป๊กเกอร์',
}

const NEXT_STREET: Record<Street, Street | 'showdown'> = {
  preflop: 'flop',
  flop: 'turn',
  turn: 'river',
  river: 'showdown',
}

const MAX_HISTORY = 15

function pushLog(s: PokerState, line: string) {
  s.log.push(line)
  if (s.log.length > 40) s.log.splice(0, s.log.length - 40)
}

function saveHistory(s: PokerState) {
  const snap = structuredClone({ ...s, history: undefined }) as unknown as PokerSnap
  delete (snap as Record<string, unknown>).history
  s.history.push(snap)
  if (s.history.length > MAX_HISTORY) s.history.shift()
}

function findSeat(s: PokerState, id: string | null | undefined) {
  return id ? s.seats.find(x => x.id === id) : undefined
}

/** Return seats ordered clockwise starting from `startId` (inclusive if inclusive=true) */
function ringFrom(seats: Seat[], startId: string, inclusive = true): Seat[] {
  if (!seats.length) return []
  const idx = seats.findIndex(x => x.id === startId)
  if (idx < 0) return seats.slice()
  const out: Seat[] = []
  for (let k = inclusive ? 0 : 1; k < seats.length + (inclusive ? 0 : 1); k++) {
    out.push(seats[(idx + k) % seats.length])
  }
  return out
}

function nextClockwise(seats: Seat[], afterId: string, pred: (x: Seat) => boolean): Seat | undefined {
  return ringFrom(seats, afterId, false).find(pred)
}

function updateBusted(s: PokerState) {
  for (const x of s.seats) {
    x.bet = 0
    x.totalBet = 0
    x.acted = false
    if (x.sitoutNextHand) {
      x.status = 'sitout'
      x.sitoutNextHand = false
    } else if (x.waitNextHand) {
      x.status = x.stack > 0 ? 'active' : 'busted'
      x.waitNextHand = false
    } else if (x.status !== 'sitout') {
      x.status = x.stack > 0 ? 'active' : 'busted'
    }
  }
}

/** Calculate Main Pot and Side Pots from seat.totalBet (+ any deadBets from players who cashed out mid-hand), returning any uncalled overbet to the bettor */
export function calculatePots(seats: Seat[], deadBets: number[] = []): { pots: Pot[]; returned: HandAward[] } {
  const contribs = [
    ...seats.map(x => ({ id: x.id, status: x.status, totalBet: x.totalBet, seat: x as Seat | null })),
    ...deadBets.filter(amt => amt > 0).map((amt, i) => ({ id: '__dead_' + i, status: 'folded' as SeatStatus, totalBet: amt, seat: null })),
  ]
  const levels = [...new Set(contribs.filter(x => x.totalBet > 0).map(x => x.totalBet))].sort((a, b) => a - b)
  const pots: Pot[] = []
  const returned: HandAward[] = []
  let prev = 0

  for (const lvl of levels) {
    const delta = lvl - prev
    prev = lvl
    const contributors = contribs.filter(x => x.totalBet >= lvl)
    const eligible = contributors.filter(x => x.status === 'active' || x.status === 'allin').map(x => x.id)
    const sliceAmt = delta * contributors.length
    if (sliceAmt <= 0) continue

    // Uncalled overbet by a single player still in the hand
    if (contributors.length === 1 && eligible.length === 1 && contributors[0].seat) {
      const seat = contributors[0].seat
      seat.stack += sliceAmt
      seat.totalBet -= sliceAmt
      returned.push({ id: seat.id, amount: sliceAmt })
      continue
    }

    // Highest contributor folded or cashed out -> dead money merges into previous pot
    if (eligible.length === 0) {
      if (pots.length > 0) pots[pots.length - 1].amount += sliceAmt
      continue
    }

    const last = pots[pots.length - 1]
    if (last && last.eligible.length === eligible.length && last.eligible.every((id, i) => id === eligible[i])) {
      last.amount += sliceAmt
    } else {
      pots.push({ amount: sliceAmt, eligible })
    }
  }

  return { pots, returned }
}

function goShowdown(s: PokerState, ctx: Ctx) {
  const { pots, returned } = calculatePots(s.seats, s.deadBets ?? [])
  for (const r of returned) {
    pushLog(s, `คืนชิปส่วนเกิน ${r.amount} ให้ ${nameOf(ctx, r.id)}`)
  }
  // Edge case: only 1 pot with 1 eligible player (e.g., all others forced sitout)
  if (pots.length === 1 && pots[0].eligible.length === 1) {
    const winId = pots[0].eligible[0]
    const seat = findSeat(s, winId)!
    seat.stack += pots[0].amount
    s.lastResult = { handNo: s.handNo, type: 'fold', awards: [{ id: winId, amount: pots[0].amount }] }
    pushLog(s, `${nameOf(ctx, winId)} ชนะ Pot ${pots[0].amount}`)
    s.phase = 'between'
    s.turnId = null
    s.currentBet = 0
    s.pots = []
    s.deadBets = []
    updateBusted(s)
    return
  }

  s.pots = pots.map(p => ({ ...p, winners: [] }))
  s.phase = 'showdown'
  s.turnId = null
  s.currentBet = 0
  for (const x of s.seats) x.bet = 0
}

function maxContenderStreetBet(s: PokerState): number {
  let max = 0
  for (const x of s.seats) {
    if ((x.status === 'active' || x.status === 'allin') && x.bet > max) max = x.bet
  }
  return max
}

function advanceAfterAction(s: PokerState, ctx: Ctx, actorId: string) {
  const contenders = s.seats.filter(x => x.status === 'active' || x.status === 'allin')
  if (contenders.length <= 1) {
    const totalPot = s.seats.reduce((sum, x) => sum + x.totalBet, 0) + (s.deadBets ?? []).reduce((a, b) => a + b, 0)
    const winner = contenders[0]
    const awards: HandAward[] = []
    if (winner && totalPot > 0) {
      winner.stack += totalPot
      awards.push({ id: winner.id, amount: totalPot })
      pushLog(s, `${nameOf(ctx, winner.id)} ชนะ ${totalPot} ชิป (ทุกคนหมอบ)`)
    }
    s.lastResult = { handNo: s.handNo, type: 'fold', awards }
    s.phase = 'between'
    s.turnId = null
    s.currentBet = 0
    s.pots = []
    s.deadBets = []
    updateBusted(s)
    return
  }

  const active = s.seats.filter(x => x.status === 'active')
  const maxBet = maxContenderStreetBet(s)

  // If <= 1 active player remains and they already cover every all-in contender, no further betting is possible
  if (active.length === 0 || (active.length === 1 && active[0].bet >= maxBet)) {
    goShowdown(s, ctx)
    return
  }

  const needAct = active.filter(x => !x.acted || x.bet < s.currentBet)
  if (needAct.length > 0) {
    // If a non-turn player sat out or cashed out, keep turnId on the current actor if they still need to act
    if (s.turnId && s.turnId !== actorId && needAct.some(x => x.id === s.turnId)) {
      return
    }
    const next = nextClockwise(s.seats, actorId, x => x.status === 'active' && (!x.acted || x.bet < s.currentBet))
    if (next) {
      s.turnId = next.id
      return
    }
  }

  // Street finished
  if (s.phase === 'river' || active.length <= 1) {
    goShowdown(s, ctx)
    return
  }

  const nextPhase = NEXT_STREET[s.phase as Street]
  if (nextPhase === 'showdown') {
    goShowdown(s, ctx)
    return
  }

  s.phase = nextPhase
  s.currentBet = 0
  s.minRaise = s.bb
  for (const x of s.seats) {
    x.bet = 0
    x.acted = false
    if (x.status === 'active') x.lastAction = undefined
  }
  const first = nextClockwise(s.seats, s.dealerId, x => x.status === 'active')
  s.turnId = first?.id ?? null
  pushLog(s, `เปิด ${nextPhase.toUpperCase()}`)
}

export function startHand(s: PokerState, ctx: Ctx): string | void {
  updateBusted(s)
  const playable = s.seats.filter(x => x.status === 'active')
  if (playable.length < 2) return 'ต้องมีผู้เล่นที่พร้อมและมีชิปอย่างน้อย 2 คน'

  s.sb = s.nextSb
  s.bb = s.nextBb
  s.ante = s.nextAnte

  if (s.handNo === 0 || !s.seats.some(x => x.id === s.dealerId)) {
    s.dealerId = playable[0].id
  } else {
    const nextD = nextClockwise(s.seats, s.dealerId, x => x.status === 'active')
    s.dealerId = nextD ? nextD.id : playable[0].id
  }

  const ring = ringFrom(s.seats, s.dealerId, true).filter(x => x.status === 'active')
  const sbSeat = ring.length === 2 ? ring[0] : ring[1]
  const bbSeat = ring.length === 2 ? ring[1] : ring[2]
  s.sbId = sbSeat.id
  s.bbId = bbSeat.id

  for (const x of s.seats) {
    x.bet = 0
    x.totalBet = 0
    x.acted = false
    x.lastAction = undefined
  }

  if (s.ante > 0) {
    for (const x of ring) {
      const paid = Math.min(s.ante, x.stack)
      x.stack -= paid
      x.totalBet += paid
      if (x.stack === 0) {
        x.status = 'allin'
        x.lastAction = `All-in ${paid}`
      }
    }
  }

  const postBlind = (seat: Seat, amt: number, label: string) => {
    const paid = Math.min(amt, seat.stack)
    seat.stack -= paid
    seat.bet += paid
    seat.totalBet += paid
    if (seat.stack === 0) {
      seat.status = 'allin'
      seat.lastAction = `${label} All-in`
    } else {
      seat.lastAction = `${label} ${paid}`
    }
  }
  postBlind(sbSeat, s.sb, 'SB')
  postBlind(bbSeat, s.bb, 'BB')

  s.handNo++
  s.phase = 'preflop'
  s.minRaise = s.bb
  s.pots = []
  s.deadBets = []
  s.lastResult = null
  pushLog(s, `--- ตาที่ ${s.handNo} (${s.sb}/${s.bb}${s.ante ? ` + Ante ${s.ante}` : ''}) · D: ${nameOf(ctx, s.dealerId)} ---`)

  const active = s.seats.filter(x => x.status === 'active')
  const maxBet = maxContenderStreetBet(s)
  s.currentBet = active.length <= 1 ? maxBet : s.bb

  if (active.length === 0 || (active.length === 1 && active[0].bet >= maxBet)) {
    goShowdown(s, ctx)
    return
  }

  const first = nextClockwise(s.seats, bbSeat.id, x => x.status === 'active')
  s.turnId = first?.id ?? null
}

export function totalPotOf(s: Pick<PokerState, 'seats' | 'pots' | 'phase' | 'deadBets'>): number {
  if (s.phase === 'showdown') return s.pots.reduce((sum, p) => sum + p.amount, 0)
  return s.seats.reduce((sum, x) => sum + x.totalBet, 0) + (s.deadBets ?? []).reduce((a, b) => a + b, 0)
}

export function legalBetBounds(s: Pick<PokerState, 'currentBet' | 'minRaise' | 'bb'>, seat: Seat) {
  const toCall = Math.max(0, s.currentBet - seat.bet)
  const maxBet = seat.bet + seat.stack
  const minFull = s.currentBet === 0 ? s.bb : s.currentBet + s.minRaise
  const minBet = Math.min(maxBet, minFull)
  const canRaise = maxBet > s.currentBet
  return { toCall, maxBet, minBet, minFull, canRaise }
}

/** Merge active seats + cashedOut entries per player id for final settlement */
export function settlementOf(s: PokerState, ctx: Ctx) {
  const map = new Map<string, { id: string; name: string; buyIn: number; stack: number; active: boolean }>()
  for (const c of s.cashedOut) {
    const prev = map.get(c.id)
    if (prev) {
      prev.buyIn += c.buyIn
      prev.stack += c.stack
    } else {
      map.set(c.id, { id: c.id, name: c.name, buyIn: c.buyIn, stack: c.stack, active: false })
    }
  }
  for (const seat of s.seats) {
    const liveChips = seat.stack + (s.phase === 'between' || s.phase === 'end' ? 0 : seat.totalBet)
    const prev = map.get(seat.id)
    if (prev) {
      prev.buyIn += seat.buyIn
      prev.stack += liveChips
      prev.active = true
      prev.name = nameOf(ctx, seat.id)
    } else {
      map.set(seat.id, { id: seat.id, name: nameOf(ctx, seat.id), buyIn: seat.buyIn, stack: liveChips, active: true })
    }
  }
  return [...map.values()]
    .map(r => ({ ...r, net: r.stack - r.buyIn }))
    .sort((a, b) => b.net - a.net)
}

export type Transfer = {
  fromId: string
  fromName: string
  toId: string
  toName: string
  amount: number
}

function greedyTransfers(items: { id: string; name: string; net: number }[]): Transfer[] {
  const debtors = items.filter(x => x.net < 0).map(x => ({ ...x, amt: -x.net })).sort((a, b) => b.amt - a.amt)
  const creditors = items.filter(x => x.net > 0).map(x => ({ ...x, amt: x.net })).sort((a, b) => b.amt - a.amt)
  const out: Transfer[] = []
  let i = 0
  let j = 0
  while (i < debtors.length && j < creditors.length) {
    const d = debtors[i]
    const c = creditors[j]
    const pay = Math.min(d.amt, c.amt)
    if (pay > 0) {
      out.push({ fromId: d.id, fromName: d.name, toId: c.id, toName: c.name, amount: pay })
    }
    d.amt -= pay
    c.amt -= pay
    if (d.amt === 0) i++
    if (c.amt === 0) j++
  }
  return out
}

/** Simplify debts into the minimum number of transfers from net balances */
export function simplifyTransfers(rows: { id: string; name: string; net: number }[]): Transfer[] {
  const nz = rows.filter(r => r.net !== 0)
  if (nz.length < 2) return []

  // Fallback for very large groups: exact 1-to-1 pairs first, then greedy largest-to-largest
  if (nz.length > 12) {
    const used = new Set<number>()
    const out: Transfer[] = []
    for (let i = 0; i < nz.length; i++) {
      if (used.has(i) || nz[i].net >= 0) continue
      const match = nz.findIndex((x, j) => !used.has(j) && x.net === -nz[i].net)
      if (match >= 0) {
        used.add(i)
        used.add(match)
        out.push({ fromId: nz[i].id, fromName: nz[i].name, toId: nz[match].id, toName: nz[match].name, amount: -nz[i].net })
      }
    }
    return [...out, ...greedyTransfers(nz.filter((_, i) => !used.has(i)))]
  }

  // Exact minimum-transfer partitioning via zero-sum subsets (m <= 12)
  const m = nz.length
  const full = (1 << m) - 1
  const sums = new Int32Array(1 << m)
  for (let mask = 1; mask <= full; mask++) {
    const lsb = mask & -mask
    const idx = Math.clz32(lsb) ^ 31
    sums[mask] = sums[mask ^ lsb] + nz[idx].net
  }
  const zeroByFirst: number[][] = Array.from({ length: m }, () => [])
  for (let mask = 1; mask <= full; mask++) {
    if (sums[mask] !== 0) continue
    const first = Math.clz32(mask & -mask) ^ 31
    zeroByFirst[first].push(mask)
  }

  const memo = new Map<number, number[]>()
  const solve = (mask: number): number[] => {
    if (mask === 0) return []
    const hit = memo.get(mask)
    if (hit) return hit
    const first = Math.clz32(mask & -mask) ^ 31
    let best: number[] = [mask]
    for (const sub of zeroByFirst[first]) {
      if ((sub & mask) !== sub) continue
      const rest = mask ^ sub
      const cand = [sub, ...solve(rest)]
      if (cand.length > best.length) best = cand
    }
    memo.set(mask, best)
    return best
  }

  const groups = solve(full)
  const out: Transfer[] = []
  for (const g of groups) {
    const sub = nz.filter((_, i) => (g & (1 << i)) !== 0)
    out.push(...greedyTransfers(sub))
  }
  return out
}

export const pokerLogic: GameLogic<PokerState> = {
  id: 'poker',
  title: 'ยุทธจักรเซียนพนัน',
  icon: 'coins',
  min: 2,
  max: 10,
  blurb: 'เล่นด้วยไพ่จริงบนโต๊ะ ให้จอกลางคุม Pot เทิร์น และตำแหน่ง ส่วนมือถือใช้ดูชิปในกระเป๋าและกด Bet / Call / Raise',
  options: [
    { key: 'stack', label: 'ชิปตั้งต้น', type: 'num', def: 1000, min: 50, max: 100000, step: 50 },
    { key: 'sb', label: 'Small Blind', type: 'num', def: 10, min: 1, max: 10000, step: 5 },
    { key: 'bb', label: 'Big Blind', type: 'num', def: 20, min: 2, max: 20000, step: 5 },
    { key: 'ante', label: 'Ante (0 = ปิด)', type: 'num', def: 0, min: 0, max: 5000, step: 5 },
    { key: 'blindMin', label: 'เพิ่ม Blind ทุก (นาที)', type: 'num', def: 0, min: 0, max: 60, step: 5, hint: '0 = Cash Game · >0 = คูณ 2 ทุก X นาที' },
  ],
  check(_n, o) {
    if (Number(o.bb) < Number(o.sb)) return 'Big Blind ต้องมากกว่าหรือเท่ากับ Small Blind'
    if (Number(o.stack) < Number(o.bb) * 2) return 'ชิปตั้งต้นควรมีอย่างน้อย 2 เท่าของ Big Blind'
    return null
  },
  setup(players, opts, _data, ctx) {
    const stack = Math.max(50, Math.round(Number(opts.stack) || 1000))
    const sb = Math.max(1, Math.round(Number(opts.sb) || 10))
    const bb = Math.max(sb, Math.round(Number(opts.bb) || 20))
    const ante = Math.max(0, Math.round(Number(opts.ante) || 0))
    const blindMin = Math.max(0, Math.round(Number(opts.blindMin) || 0))

    const s: PokerState = {
      seats: players.map(p => ({
        id: p.id,
        stack,
        buyIn: stack,
        status: 'active',
        bet: 0,
        totalBet: 0,
        acted: false,
      })),
      cashedOut: [],
      knownIds: players.map(p => p.id),
      defaultStack: stack,
      sb,
      bb,
      ante,
      nextSb: sb,
      nextBb: bb,
      nextAnte: ante,
      blindMin,
      blindLevel: 1,
      blindNextAt: blindMin > 0 ? ctx.now + blindMin * 60_000 : 0,
      handNo: 0,
      phase: 'between',
      dealerId: '',
      sbId: null,
      bbId: null,
      turnId: null,
      currentBet: 0,
      minRaise: bb,
      pots: [],
      deadBets: [],
      lastResult: null,
      log: [],
      history: [],
    }
    startHand(s, ctx)
    return s
  },
  tick(s, ctx) {
    if (s.blindMin > 0 && s.blindNextAt > 0 && ctx.now >= s.blindNextAt && s.phase !== 'end') {
      while (ctx.now >= s.blindNextAt) {
        s.nextSb *= 2
        s.nextBb *= 2
        s.nextAnte *= 2
        s.blindLevel++
        s.blindNextAt += s.blindMin * 60_000
      }
      if (s.phase === 'between') {
        s.sb = s.nextSb
        s.bb = s.nextBb
        s.ante = s.nextAnte
      }
      pushLog(s, `ระดับ Blind ${s.blindLevel}: ${s.nextSb}/${s.nextBb} (เริ่มตาถัดไป)`)
      return true
    }
    return false
  },
  act(s, by, a, ctx) {
    if (!a?.t) return 'คำสั่งไม่ถูกต้อง'
    if (s.phase === 'end' && a.t !== 'undo') return 'เกมจบแล้ว'

    /* ---------- Host-only table & flow actions ---------- */
    if (a.t === 'undo') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const snap = s.history.pop()
      if (!snap) return 'ไม่มีประวัติให้ย้อนกลับ'
      const hist = s.history
      Object.assign(s, snap)
      s.history = hist
      return
    }

    if (a.t === 'pickWinner') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      if (s.phase !== 'showdown') return 'ยังไม่ถึงช่วงเปิดไพ่'
      const pot = s.pots[Number(a.pot)]
      if (!pot || !pot.eligible.includes(a.id)) return 'ผู้เล่นนี้ไม่มีสิทธิ์รับ Pot นี้'
      const cur = pot.winners ?? []
      pot.winners = cur.includes(a.id) ? cur.filter(x => x !== a.id) : [...cur, a.id]
      return
    }

    if (a.t === 'confirmShowdown') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      if (s.phase !== 'showdown') return 'ยังไม่ถึงช่วงเปิดไพ่'
      if (s.pots.some(p => !p.winners?.length)) return 'กรุณาเลือกผู้ชนะให้ครบทุก Pot'
      saveHistory(s)
      const awarded = new Map<string, number>()
      const clockwise = ringFrom(s.seats, s.dealerId, false).map(x => x.id)
      for (let pi = 0; pi < s.pots.length; pi++) {
        const pot = s.pots[pi]
        const winners = (pot.winners ?? []).slice().sort((x, y) => clockwise.indexOf(x) - clockwise.indexOf(y))
        const base = Math.floor(pot.amount / winners.length)
        const rem = pot.amount % winners.length
        winners.forEach((wid, wi) => {
          const share = base + (wi < rem ? 1 : 0)
          const seat = findSeat(s, wid)
          if (seat) seat.stack += share
          awarded.set(wid, (awarded.get(wid) ?? 0) + share)
        })
        const label = pi === 0 ? 'Main Pot' : `Side Pot ${pi}`
        pushLog(s, `${label} (${pot.amount}) → ${winners.map(id => nameOf(ctx, id)).join(' & ')}`)
      }
      s.lastResult = {
        handNo: s.handNo,
        type: 'showdown',
        awards: [...awarded.entries()].map(([id, amount]) => ({ id, amount })),
      }
      s.phase = 'between'
      s.pots = []
      s.deadBets = []
      s.turnId = null
      s.currentBet = 0
      updateBusted(s)
      return
    }

    if (a.t === 'startHand') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      if (s.phase !== 'between') return 'ตานี้ยังไม่จบ'
      saveHistory(s)
      const e = startHand(s, ctx)
      if (e) { s.history.pop(); return e }
      return
    }

    if (a.t === 'moveSeat') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const i = s.seats.findIndex(x => x.id === a.id)
      const dir = a.dir === -1 ? -1 : 1
      const j = i + dir
      if (i < 0 || j < 0 || j >= s.seats.length) return 'เลื่อนไม่ได้แล้ว'
      saveHistory(s)
      ;[s.seats[i], s.seats[j]] = [s.seats[j], s.seats[i]]
      pushLog(s, `สลับที่นั่ง ${nameOf(ctx, s.seats[i].id)} ↔ ${nameOf(ctx, s.seats[j].id)}`)
      return
    }

    if (a.t === 'swapSeats') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const i = s.seats.findIndex(x => x.id === a.id1)
      const j = s.seats.findIndex(x => x.id === a.id2)
      if (i < 0 || j < 0 || i === j) return 'เลือกผู้เล่น 2 คนเพื่อสลับที่นั่ง'
      saveHistory(s)
      ;[s.seats[i], s.seats[j]] = [s.seats[j], s.seats[i]]
      pushLog(s, `สลับที่นั่ง ${nameOf(ctx, a.id1)} ↔ ${nameOf(ctx, a.id2)}`)
      return
    }

    if (a.t === 'setDealer') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const seat = findSeat(s, a.id)
      if (!seat) return 'ไม่พบผู้เล่น'
      saveHistory(s)
      s.dealerId = seat.id
      pushLog(s, `ย้ายปุ่ม Dealer ไปที่ ${nameOf(ctx, seat.id)}`)
      return
    }

    if (a.t === 'admit') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const p = ctx.players.find(x => x.id === a.id)
      if (!p) return 'ไม่พบผู้เล่นในห้อง'
      if (s.seats.some(x => x.id === a.id)) return 'ผู้เล่นนี้อยู่ในโต๊ะแล้ว'
      const stack = Math.max(1, Math.round(Number(a.stack) || s.defaultStack))
      saveHistory(s)
      if (!s.knownIds.includes(a.id)) s.knownIds.push(a.id)
      const seat: Seat = {
        id: a.id,
        stack,
        buyIn: stack,
        status: s.phase === 'between' ? 'active' : 'sitout',
        waitNextHand: s.phase !== 'between',
        bet: 0,
        totalBet: 0,
        acted: false,
      }
      const at = typeof a.idx === 'number' ? Math.max(0, Math.min(s.seats.length, a.idx)) : s.seats.length
      s.seats.splice(at, 0, seat)
      pushLog(s, `${p.name} เข้าโต๊ะ (${stack} ชิป${seat.waitNextHand ? ' · เริ่มเล่นตาหน้า' : ''})`)
      return
    }

    if (a.t === 'dismissWaiting') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      if (!s.knownIds.includes(a.id)) s.knownIds.push(a.id)
      return
    }

    if (a.t === 'toggleSitout') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const seat = findSeat(s, a.id)
      if (!seat) return 'ไม่พบผู้เล่น'
      if (seat.status === 'busted') return 'ผู้เล่นนี้ชิปหมดแล้ว กรุณาเติมชิปก่อน'
      saveHistory(s)
      if (seat.status === 'sitout') {
        if (s.phase === 'between') {
          seat.status = seat.stack > 0 ? 'active' : 'busted'
          seat.waitNextHand = false
          pushLog(s, `${nameOf(ctx, seat.id)} กลับมาเล่นแล้ว`)
        } else {
          seat.waitNextHand = !seat.waitNextHand
          pushLog(s, `${nameOf(ctx, seat.id)} ${seat.waitNextHand ? 'จะเข้าเล่นในตาหน้า' : 'ยังพักอยู่'}`)
        }
        return
      }
      if (s.phase === 'between') {
        seat.status = 'sitout'
        seat.waitNextHand = false
        pushLog(s, `${nameOf(ctx, seat.id)} พักชั่วคราว`)
        return
      }
      if (seat.status === 'allin' || (s.phase === 'showdown' && seat.status === 'active')) {
        seat.sitoutNextHand = !seat.sitoutNextHand
        pushLog(s, `${nameOf(ctx, seat.id)} ${seat.sitoutNextHand ? 'จะพักหลังจบตานี้' : 'ยกเลิกการพักหลังจบตา'}`)
        return
      }
      if (seat.status === 'folded') {
        seat.status = 'sitout'
        seat.waitNextHand = false
        pushLog(s, `${nameOf(ctx, seat.id)} พักชั่วคราว`)
        return
      }
      // active mid-betting: auto-fold then sit out
      seat.status = 'sitout'
      seat.waitNextHand = false
      seat.acted = true
      seat.lastAction = 'พัก (Fold)'
      pushLog(s, `${nameOf(ctx, seat.id)} พัก (หมอบอัตโนมัติ)`)
      advanceAfterAction(s, ctx, seat.id)
      return
    }

    if (a.t === 'rebuy') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const seat = findSeat(s, a.id)
      if (!seat) return 'ไม่พบผู้เล่น'
      const amt = Math.round(Number(a.amount))
      if (!(amt > 0)) return 'จำนวนชิปต้องมากกว่า 0'
      saveHistory(s)
      seat.stack += amt
      seat.buyIn += amt
      if (seat.status === 'busted') {
        if (s.phase === 'between') {
          seat.status = 'active'
        } else {
          seat.status = 'sitout'
          seat.waitNextHand = true
        }
      }
      pushLog(s, `${nameOf(ctx, seat.id)} เติมชิป +${amt} (รวม ${seat.stack})`)
      return
    }

    if (a.t === 'cashOut') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const idx = s.seats.findIndex(x => x.id === a.id)
      if (idx < 0) return 'ไม่พบผู้เล่น'
      const seat = s.seats[idx]
      if (s.phase !== 'between') {
        if (seat.status === 'allin' || (s.phase === 'showdown' && seat.status === 'active')) {
          return 'ผู้เล่นนี้ยังมีส่วนร่วมใน Pot ตานี้ รอจบตาก่อนนำออก'
        }
      }
      saveHistory(s)
      const wasActiveMidHand = s.phase !== 'between' && s.phase !== 'showdown' && seat.status === 'active'
      if (wasActiveMidHand) {
        seat.status = 'folded'
        seat.acted = true
        seat.lastAction = 'ออก (Fold)'
        pushLog(s, `${nameOf(ctx, seat.id)} ออกจากโต๊ะ (หมอบอัตโนมัติ)`)
        advanceAfterAction(s, ctx, seat.id)
      }
      const curIdx = s.seats.findIndex(x => x.id === a.id)
      if (curIdx >= 0) {
        if (s.phase !== 'between' && s.phase !== 'showdown' && seat.totalBet > 0) {
          s.deadBets ??= []
          s.deadBets.push(seat.totalBet)
        }
        if (s.dealerId === a.id && s.seats.length > 1) {
          const prevIdx = (curIdx - 1 + s.seats.length) % s.seats.length
          s.dealerId = s.seats[prevIdx].id
        }
        s.cashedOut.push({ id: seat.id, name: nameOf(ctx, seat.id), stack: seat.stack, buyIn: seat.buyIn })
        s.seats.splice(curIdx, 1)
        pushLog(s, `${nameOf(ctx, seat.id)} ออกจากโต๊ะ (เหลือชิป ${seat.stack})`)
      }
      return
    }

    if (a.t === 'setBlinds') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      const sb = Math.max(1, Math.round(Number(a.sb) || 1))
      const bb = Math.max(sb, Math.round(Number(a.bb) || sb))
      const ante = Math.max(0, Math.round(Number(a.ante) || 0))
      saveHistory(s)
      s.nextSb = sb
      s.nextBb = bb
      s.nextAnte = ante
      if (s.phase === 'between') {
        s.sb = sb
        s.bb = bb
        s.ante = ante
      }
      pushLog(s, `ตั้ง Blind ใหม่: ${sb}/${bb}${ante ? ` + Ante ${ante}` : ''}`)
      return
    }

    if (a.t === 'endGame') {
      if (by !== HOST) return 'เฉพาะจอกลางเท่านั้น'
      if (s.phase !== 'between') return 'กรุณาจบตานี้ก่อนสรุปยอดเลิกวง'
      saveHistory(s)
      s.phase = 'end'
      s.turnId = null
      pushLog(s, 'สรุปบัญชีและปิดวง')
      return
    }

    /* ---------- Player betting actions ---------- */
    if (s.phase !== 'preflop' && s.phase !== 'flop' && s.phase !== 'turn' && s.phase !== 'river') {
      return 'ตอนนี้ไม่ใช่ช่วงวางเดิมพัน'
    }
    if (by !== s.turnId) return 'ยังไม่ถึงตาของคุณ'
    const seat = findSeat(s, by)
    if (!seat || seat.status !== 'active') return 'คุณไม่สามารถเล่นในตานี้ได้'

    const { toCall, maxBet, minBet, canRaise } = legalBetBounds(s, seat)

    if (a.t === 'fold') {
      saveHistory(s)
      seat.status = 'folded'
      seat.acted = true
      seat.lastAction = 'หมอบ'
      pushLog(s, `${nameOf(ctx, seat.id)} หมอบ`)
      advanceAfterAction(s, ctx, seat.id)
      return
    }

    if (a.t === 'check') {
      if (toCall > 0) return `ต้อง Call อย่างน้อย ${toCall}`
      saveHistory(s)
      seat.acted = true
      seat.lastAction = 'Check'
      pushLog(s, `${nameOf(ctx, seat.id)} Check`)
      advanceAfterAction(s, ctx, seat.id)
      return
    }

    if (a.t === 'call') {
      if (toCall <= 0) return 'ตอนนี้ Check ฟรีได้'
      saveHistory(s)
      const paid = Math.min(toCall, seat.stack)
      seat.stack -= paid
      seat.bet += paid
      seat.totalBet += paid
      seat.acted = true
      if (seat.stack === 0) {
        seat.status = 'allin'
        seat.lastAction = `All-in ${seat.bet}`
        pushLog(s, `${nameOf(ctx, seat.id)} Call All-in (${seat.bet})`)
      } else {
        seat.lastAction = `Call ${seat.bet}`
        pushLog(s, `${nameOf(ctx, seat.id)} Call ${seat.bet}`)
      }
      advanceAfterAction(s, ctx, seat.id)
      return
    }

    if (a.t === 'bet') {
      if (!canRaise) return 'ไม่สามารถเกทับได้ (All-in ได้เฉพาะเท่าที่มี)'
      const target = Math.round(Number(a.to))
      if (!Number.isFinite(target) || target <= s.currentBet) return 'ยอดเดิมพันต้องสูงกว่าเดิม'
      if (target > maxBet) return 'ชิปไม่พอ'
      const isAllIn = target === maxBet
      if (!isAllIn && target < minBet) return `ต้องลงอย่างน้อย ${minBet}`

      saveHistory(s)
      const add = target - seat.bet
      const raiseDelta = target - s.currentBet
      const wasZero = s.currentBet === 0
      const fullRaise = wasZero ? target >= s.bb : raiseDelta >= s.minRaise

      seat.stack -= add
      seat.bet = target
      seat.totalBet += add
      seat.acted = true
      s.currentBet = target

      if (fullRaise) {
        s.minRaise = wasZero ? target : raiseDelta
        for (const other of s.seats) {
          if (other.id !== seat.id && other.status === 'active') other.acted = false
        }
      }

      if (isAllIn) {
        seat.status = 'allin'
        seat.lastAction = `All-in ${target}`
        pushLog(s, `${nameOf(ctx, seat.id)} All-in ${target}!`)
      } else {
        const verb = wasZero ? 'Bet' : 'Raise'
        seat.lastAction = `${verb} ${target}`
        pushLog(s, `${nameOf(ctx, seat.id)} ${verb} เป็น ${target}`)
      }
      advanceAfterAction(s, ctx, seat.id)
      return
    }

    return 'คำสั่งไม่ถูกต้อง'
  },
  pub(s, ctx) {
    const seatedIds = new Set(s.seats.map(x => x.id))
    const waiting = ctx.players.filter(p => !seatedIds.has(p.id) && !s.knownIds.includes(p.id))
    const rejoinable = ctx.players.filter(p => !seatedIds.has(p.id) && s.knownIds.includes(p.id))
    const settlement = settlementOf(s, ctx)
    return {
      seats: s.seats,
      waiting,
      rejoinable,
      defaultStack: s.defaultStack,
      sb: s.sb,
      bb: s.bb,
      ante: s.ante,
      nextSb: s.nextSb,
      nextBb: s.nextBb,
      nextAnte: s.nextAnte,
      blindMin: s.blindMin,
      blindLevel: s.blindLevel,
      blindNextAt: s.blindNextAt,
      handNo: s.handNo,
      phase: s.phase,
      dealerId: s.dealerId,
      sbId: s.sbId,
      bbId: s.bbId,
      turnId: s.turnId,
      currentBet: s.currentBet,
      minRaise: s.minRaise,
      pot: totalPotOf(s),
      pots: s.pots,
      lastResult: s.lastResult,
      settlement,
      transfers: simplifyTransfers(settlement),
      canUndo: s.history.length > 0,
      log: s.log,
    }
  },
  priv(s, pid) {
    const seatIdx = s.seats.findIndex(x => x.id === pid)
    if (seatIdx < 0) return { seated: false, cashedOut: s.cashedOut.some(c => c.id === pid) }
    const seat = s.seats[seatIdx]
    const bounds = legalBetBounds(s, seat)
    return {
      seated: true,
      seatNo: seatIdx + 1,
      seat,
      isDealer: s.dealerId === pid,
      isSb: s.sbId === pid,
      isBb: s.bbId === pid,
      isTurn: s.turnId === pid,
      ...bounds,
    }
  },
}
