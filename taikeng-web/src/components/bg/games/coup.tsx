'use client'
// รัฐประหาร (Coup): bluff about your two hidden characters, last one with influence wins.
import { useState } from 'react'
import { HOST, nameOf, shuffled, type Ctx, type GameLogic } from '@/lib/bg/types'
import { Chip, Countdown, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type Role = 'duke' | 'assassin' | 'captain' | 'ambassador' | 'contessa'
type Kind = 'income' | 'foreign' | 'coup' | 'tax' | 'assassinate' | 'steal' | 'exchange'
type Card = { role: Role; dead: boolean }
type Pl = { id: string; cards: Card[]; coins: number }
type Stage = 'challenge' | 'block' | 'blockChallenge' | 'resolve' | 'exchange' | 'done'
type Pending = { kind: Kind; actor: string; target: string | null; stage: Stage; blocker: string | null; blockRole: Role | null; passed: string[]; until: number; exch: Role[] | null }
type S = {
  pl: Pl[]
  deck: Role[]
  turn: number
  phase: 'turn' | 'pending' | 'lose' | 'end'
  pending: Pending | null
  loss: string[]
  winner: string | null
  wait: number
  log: string[]
}

export const RN: Record<Role, string> = { duke: 'Duke', assassin: 'Assassin', captain: 'Captain', ambassador: 'Ambassador', contessa: 'Contessa' }
const KN: Record<Kind, string> = { income: 'รายได้ +1', foreign: 'ความช่วยเหลือต่างชาติ +2', coup: 'รัฐประหาร (7)', tax: 'เก็บภาษี +3', assassinate: 'ลอบสังหาร (3)', steal: 'ขโมย 2', exchange: 'แลกเปลี่ยน' }
const CLAIM: Partial<Record<Kind, Role>> = { tax: 'duke', assassinate: 'assassin', steal: 'captain', exchange: 'ambassador' }
const BLOCK: Partial<Record<Kind, Role[]>> = { foreign: ['duke'], assassinate: ['contessa'], steal: ['captain', 'ambassador'] }
const TARGETED: Kind[] = ['coup', 'assassinate', 'steal']

const P = (s: S, id: string) => s.pl.find(p => p.id === id)!
const alive = (p: Pl) => p.cards.some(c => !c.dead)
const living = (s: S) => s.pl.filter(alive).map(p => p.id)

function eligible(s: S): string[] {
  const pd = s.pending
  if (!pd) return []
  let ids: string[] = []
  if (pd.stage === 'challenge') ids = living(s).filter(id => id !== pd.actor)
  if (pd.stage === 'block') ids = pd.kind === 'foreign' ? living(s).filter(id => id !== pd.actor) : pd.target && alive(P(s, pd.target)) ? [pd.target] : []
  if (pd.stage === 'blockChallenge') ids = living(s).filter(id => id !== pd.blocker)
  return ids.filter(id => !pd.passed.includes(id))
}

function swapCard(s: S, id: string, role: Role, rnd: () => number) {
  const p = P(s, id)
  const c = p.cards.find(c => !c.dead && c.role === role)!
  s.deck.push(c.role)
  s.deck = shuffled(s.deck, rnd)
  c.role = s.deck.pop()!
}

function afterChallengeOk(pd: Pending) {
  pd.passed = []
  pd.until = 0
  pd.stage = pd.kind === 'steal' || pd.kind === 'assassinate' ? 'block' : 'resolve'
}

function resolve(s: S, ctx: Ctx) {
  const pd = s.pending!
  const a = P(s, pd.actor)
  const t = pd.target ? P(s, pd.target) : null
  switch (pd.kind) {
    case 'foreign': a.coins += 2; break
    case 'tax': a.coins += 3; break
    case 'steal': { const n = Math.min(2, t!.coins); t!.coins -= n; a.coins += n; s.log.push(`${nameOf(ctx, a.id)} ขโมย ${n} เหรียญจาก ${nameOf(ctx, t!.id)}`); break }
    case 'assassinate': if (t && alive(t)) s.loss.push(t.id); break
    case 'exchange': {
      pd.exch = [s.deck.pop()!, s.deck.pop()!].filter(Boolean) as Role[]
      pd.stage = 'exchange'
      return
    }
  }
  pd.stage = 'done'
}

function nextTurn(s: S) {
  const n = s.pl.length
  for (let k = 1; k <= n; k++) {
    const i = (s.turn + k) % n
    if (alive(s.pl[i])) { s.turn = i; break }
  }
  s.phase = 'turn'
}

function pump(s: S, ctx: Ctx) {
  for (let guard = 0; guard < 50; guard++) {
    while (s.loss.length) {
      const p = P(s, s.loss[0])
      const live = p.cards.filter(c => !c.dead)
      if (live.length === 0) { s.loss.shift(); continue }
      if (live.length === 1) { live[0].dead = true; s.log.push(`${nameOf(ctx, p.id)} เสีย${RN[live[0].role]} (ตกรอบ)`); s.loss.shift(); continue }
      s.phase = 'lose'; return
    }
    const left = living(s)
    if (left.length <= 1) { s.phase = 'end'; s.winner = left[0] ?? null; s.pending = null; return }
    const pd = s.pending
    if (!pd) { if (!alive(s.pl[s.turn])) nextTurn(s); s.phase = 'turn'; return }
    if (pd.stage === 'resolve') { resolve(s, ctx); continue }
    if (pd.stage === 'done') { s.pending = null; nextTurn(s); return }
    if (pd.stage === 'exchange') { s.phase = 'pending'; return }
    if (eligible(s).length === 0) {
      if (pd.stage === 'challenge') afterChallengeOk(pd)
      else if (pd.stage === 'block') pd.stage = 'resolve'
      else if (pd.stage === 'blockChallenge') { s.log.push(`${nameOf(ctx, pd.blocker!)} บล็อกสำเร็จ`); pd.stage = 'done' }
      continue
    }
    s.phase = 'pending'
    if (!pd.until) pd.until = ctx.now + s.wait * 1000
    return
  }
}

const logic: GameLogic<S> = {
  id: 'coup', title: 'ศึกชิงอำนาจวังหลวง', icon: 'crown', min: 2, max: 6,
  blurb: 'ทุกคนมีการ์ดคว่ำ 2 ใบ อ้างว่าเป็นตัวละครไหนก็ได้เพื่อใช้พลัง จะบลัฟก็ได้ ถ้าโดนท้าแล้วไม่มีจริงต้องเสียการ์ด',
  options: [{ key: 'wait', label: 'เวลารอท้า/บล็อก (วินาที)', type: 'num', def: 15, min: 5, max: 60 }],
  setup(players, o, _d, ctx) {
    let deck = shuffled((['duke', 'assassin', 'captain', 'ambassador', 'contessa'] as Role[]).flatMap(r => [r, r, r]), ctx.rnd)
    const pl = players.map(p => ({ id: p.id, cards: [{ role: deck.pop()!, dead: false }, { role: deck.pop()!, dead: false }], coins: 2 }))
    const turn = Math.floor(ctx.rnd() * pl.length)
    if (pl.length === 2) pl[turn].coins = 1
    deck = shuffled(deck, ctx.rnd)
    return { pl, deck, turn, phase: 'turn', pending: null, loss: [], winner: null, wait: o.wait ?? 15, log: [] }
  },
  tick(s, ctx) {
    const pd = s.pending
    if (s.phase !== 'pending' || !pd || !pd.until || ctx.now < pd.until) return false
    if (pd.stage === 'exchange') return false
    pd.passed.push(...eligible(s))
    pd.until = 0
    pump(s, ctx)
    return true
  },
  act(s, by, a, ctx) {
    if (s.phase === 'end') return 'เกมจบแล้ว'
    const pd = s.pending
    if (a.t === 'do') {
      if (s.phase !== 'turn' || s.pl[s.turn].id !== by) return 'ยังไม่ถึงตาคุณ'
      const me = P(s, by)
      const kind = a.kind as Kind
      if (!KN[kind]) return 'ไม่มีการกระทำนี้'
      if (me.coins >= 10 && kind !== 'coup') return 'มี 10 เหรียญขึ้นไป ต้องรัฐประหาร'
      const target = TARGETED.includes(kind) ? String(a.target ?? '') : null
      if (target !== null) {
        if (target === by || !s.pl.some(p => p.id === target && alive(p))) return 'เลือกเป้าหมายที่ยังอยู่ในเกม'
      }
      if (kind === 'coup' && me.coins < 7) return 'ต้องมี 7 เหรียญ'
      if (kind === 'assassinate' && me.coins < 3) return 'ต้องมี 3 เหรียญ'
      if (kind === 'coup') me.coins -= 7
      if (kind === 'assassinate') me.coins -= 3
      s.log.push(`${nameOf(ctx, by)}: ${KN[kind]}${target ? ' ใส่ ' + nameOf(ctx, target) : ''}${CLAIM[kind] ? ' (อ้าง' + RN[CLAIM[kind]!] + ')' : ''}`)
      if (kind === 'income') { me.coins += 1; nextTurn(s); return }
      if (kind === 'coup') { s.pending = { kind, actor: by, target, stage: 'done', blocker: null, blockRole: null, passed: [], until: 0, exch: null }; s.loss.push(target!); pump(s, ctx); return }
      s.pending = { kind, actor: by, target, stage: CLAIM[kind] ? 'challenge' : 'block', blocker: null, blockRole: null, passed: [], until: 0, exch: null }
      pump(s, ctx); return
    }
    if (a.t === 'lose') {
      if (s.phase !== 'lose' || s.loss[0] !== by) return 'ยังไม่ต้องเสียการ์ด'
      const c = P(s, by).cards[a.i]
      if (!c || c.dead) return 'เลือกการ์ดที่ยังคว่ำอยู่'
      c.dead = true
      s.log.push(`${nameOf(ctx, by)} เปิดทิ้ง${RN[c.role]}`)
      s.loss.shift(); pump(s, ctx); return
    }
    if (a.t === 'keep') {
      if (!pd || pd.stage !== 'exchange' || pd.actor !== by) return 'ไม่ได้อยู่ในการแลกเปลี่ยน'
      const me = P(s, by)
      const live = me.cards.filter(c => !c.dead)
      const pool = [...live.map(c => c.role), ...(pd.exch ?? [])]
      const keep: number[] = [...new Set<number>((a.keep ?? []).map(Number))]
      if (keep.length !== live.length || keep.some(i => !(i >= 0 && i < pool.length))) return `เลือกเก็บ ${live.length} ใบ`
      live.forEach((c, k) => { c.role = pool[keep[k]] })
      pool.forEach((r, i) => { if (!keep.includes(i)) s.deck.push(r) })
      s.deck = shuffled(s.deck, ctx.rnd)
      pd.exch = null; pd.stage = 'done'; pump(s, ctx); return
    }
    if (!pd || s.phase !== 'pending' || pd.stage === 'exchange') return 'ไม่มีอะไรให้ตอบตอนนี้'
    if (by !== HOST && !eligible(s).includes(by)) return 'คุณตอบไม่ได้ในช่วงนี้'
    if (a.t === 'pass') {
      if (by === HOST) pd.passed.push(...eligible(s)); else pd.passed.push(by)
      pump(s, ctx); return
    }
    if (a.t === 'challenge' && (pd.stage === 'challenge' || pd.stage === 'blockChallenge')) {
      const claimer = pd.stage === 'challenge' ? pd.actor : pd.blocker!
      const role = pd.stage === 'challenge' ? CLAIM[pd.kind]! : pd.blockRole!
      const has = P(s, claimer).cards.some(c => !c.dead && c.role === role)
      s.log.push(`${nameOf(ctx, by)} ท้า ${nameOf(ctx, claimer)} ว่าไม่มี${RN[role]}`)
      pd.until = 0
      if (has) {
        s.log.push(`${nameOf(ctx, claimer)} มี${RN[role]}จริง ${nameOf(ctx, by)} เสียการ์ด`)
        swapCard(s, claimer, role, ctx.rnd)
        s.loss.push(by)
        if (pd.stage === 'challenge') afterChallengeOk(pd)
        else pd.stage = 'done'
      } else {
        s.log.push(`${nameOf(ctx, claimer)} ไม่มี${RN[role]} เสียการ์ด`)
        s.loss.push(claimer)
        if (pd.stage === 'challenge') {
          if (pd.kind === 'assassinate') P(s, pd.actor).coins += 3
          pd.stage = 'done'
        } else pd.stage = 'resolve'
      }
      pump(s, ctx); return
    }
    if (a.t === 'block' && pd.stage === 'block') {
      const role = a.role as Role
      if (!BLOCK[pd.kind]?.includes(role)) return 'บล็อกด้วยตัวละครนี้ไม่ได้'
      pd.blocker = by; pd.blockRole = role; pd.stage = 'blockChallenge'; pd.passed = []; pd.until = 0
      s.log.push(`${nameOf(ctx, by)} บล็อก (อ้าง${RN[role]})`)
      pump(s, ctx); return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s) {
    const pd = s.pending
    return {
      pl: s.pl.map(p => ({ id: p.id, coins: p.coins, dead: p.cards.filter(c => c.dead).map(c => c.role), live: p.cards.filter(c => !c.dead).length })),
      turn: s.pl[s.turn]?.id, phase: s.phase, loser: s.loss[0] ?? null, winner: s.winner, deck: s.deck.length, log: s.log,
      pd: pd && { kind: pd.kind, actor: pd.actor, target: pd.target, stage: pd.stage, blocker: pd.blocker, blockRole: pd.blockRole, until: pd.until, eligible: eligible(s), claim: CLAIM[pd.kind] ?? null },
      all: s.phase === 'end' ? s.pl.map(p => ({ id: p.id, cards: p.cards })) : null,
    }
  },
  priv(s, pid) {
    const p = P(s, pid)
    const pd = s.pending
    return { cards: p.cards, exch: pd?.stage === 'exchange' && pd.actor === pid ? pd.exch : null }
  },
}

function Table({ g }: { g: any }) {
  return (
    <div className="cp-table">
      {g.pl.map((p: any) => (
        <div key={p.id} className={'cp-seat' + (g.turn === p.id && g.phase !== 'end' ? ' on' : '') + (p.live ? '' : ' out')}>
          <Chip id={p.id} />
          <span className="cp-coins mono">{p.coins} เหรียญ</span>
          <span className="cp-cards">
            {Array.from({ length: p.live }, (_, i) => <i key={'l' + i} className="cp-card back" />)}
            {p.dead.map((r: Role, i: number) => <i key={'d' + i} className="cp-card dead">{RN[r]}</i>)}
          </span>
        </div>
      ))}
    </div>
  )
}

function PendingLine({ g }: { g: any }) {
  const name = useName()
  const pd = g.pd
  if (!pd) return null
  return (
    <div className="cp-pending">
      <b>{name(pd.actor)}: {KN[pd.kind as Kind]}{pd.target ? ' → ' + name(pd.target) : ''}</b>
      {pd.stage === 'challenge' && <span>อ้างว่าเป็น {RN[pd.claim as Role]} มีใครจะท้าไหม</span>}
      {pd.stage === 'block' && <span>{pd.kind === 'foreign' ? 'ใครจะอ้างดยุกบล็อกไหม' : name(pd.target) + ' จะบล็อกไหม'}</span>}
      {pd.stage === 'blockChallenge' && <span>{name(pd.blocker)} บล็อกโดยอ้าง{RN[pd.blockRole as Role]} มีใครจะท้าไหม</span>}
      {pd.stage === 'exchange' && <span>{name(pd.actor)} กำลังเลือกการ์ด</span>}
      {pd.until > 0 && <Countdown until={pd.until} />}
    </div>
  )
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  if (g.phase === 'end') {
    return (
      <div className="bg-stage center">
        <h1 className="h1">{name(g.winner)} ชนะ</h1>
        <div className="cp-table">{g.all.map((p: any) => <div key={p.id} className="cp-seat"><Chip id={p.id} /><span className="cp-cards">{p.cards.map((c: Card, i: number) => <i key={i} className={'cp-card' + (c.dead ? ' dead' : '')}>{RN[c.role]}</i>)}</span></div>)}</div>
        <Log lines={g.log} />
      </div>
    )
  }
  return (
    <div className="bg-stage">
      <Table g={g} />
      <div className="cp-status">
        {g.phase === 'turn' && <b>ตาของ {name(g.turn)}</b>}
        {g.phase === 'lose' && <b>{name(g.loser)} เลือกการ์ดที่จะเปิดทิ้ง</b>}
        {g.phase === 'pending' && <PendingLine g={g} />}
        {g.phase === 'pending' && g.pd?.stage !== 'exchange' && <button className="btn btn-ghost" onClick={() => host({ t: 'pass' })}>ทุกคนผ่าน</button>}
      </div>
      <Log lines={g.log} />
      <p className="small muted">กองกลางเหลือ {g.deck} ใบ</p>
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  const [pick, setPick] = useState<Kind | null>(null)
  const [keep, setKeep] = useState<number[]>([])
  const mine = g.pl.find((p: any) => p.id === myId)
  const myTurn = g.phase === 'turn' && g.turn === myId
  const pd = g.pd
  const canRespond = g.phase === 'pending' && pd?.eligible.includes(myId)
  const others = g.pl.filter((p: any) => p.id !== myId && p.live > 0).map((p: any) => p.id)
  return (
    <div className="bg-stack">
      <div className="cp-hand">
        {/* your roles stay hidden from people beside you: press and hold to look */}
        <Hold label="กดค้างเพื่อดูการ์ดของคุณ">
          <div className="cp-hand-in">
            {me.cards.map((c: Card, i: number) => <div key={i} className={'cp-mycard' + (c.dead ? ' dead' : '')}><b>{RN[c.role]}</b>{c.dead && <small>เปิดแล้ว</small>}</div>)}
          </div>
        </Hold>
        <div className="cp-mycoins"><b className="mono">{mine?.coins}</b><small>เหรียญ</small></div>
      </div>
      {g.phase === 'end' && <Section title={name(g.winner) + ' ชนะ'}><p className="muted">จบเกม</p></Section>}
      {myTurn && (
        <Section title="ตาของคุณ เลือกการกระทำ">
          <div className="cp-acts">
            {(Object.keys(KN) as Kind[]).map(k => (
              <button key={k} className="btn btn-sec" aria-pressed={pick === k}
                disabled={(mine.coins >= 10 && k !== 'coup') || (k === 'coup' && mine.coins < 7) || (k === 'assassinate' && mine.coins < 3)}
                onClick={() => (TARGETED.includes(k) ? setPick(k) : act({ t: 'do', kind: k }))}>
                <span>{KN[k]}</span>{CLAIM[k] && <small className="muted">{RN[CLAIM[k]!]}</small>}
              </button>
            ))}
          </div>
          {pick && <><p className="small">เลือกเป้าหมาย: {KN[pick]}</p><PickPlayer ids={others} onPick={id => { act({ t: 'do', kind: pick, target: id }); setPick(null) }} /></>}
        </Section>
      )}
      {g.phase === 'pending' && <PendingLine g={g} />}
      {canRespond && (
        <Section title="ตอบโต้">
          <div className="bg-row wrap">
            <button className="btn btn-sec grow" onClick={() => act({ t: 'pass' })}>ผ่าน</button>
            {(pd.stage === 'challenge' || pd.stage === 'blockChallenge') && <button className="btn btn-sec grow" onClick={() => act({ t: 'challenge' })}>ท้า</button>}
            {pd.stage === 'block' && BLOCK[pd.kind as Kind]?.map(r => <button key={r} className="btn btn-sec grow" onClick={() => act({ t: 'block', role: r })}>บล็อก (อ้าง{RN[r]})</button>)}
          </div>
        </Section>
      )}
      {g.phase === 'lose' && g.loser === myId && (
        <Section title="เลือกการ์ดที่จะเปิดทิ้ง">
          <div className="bg-row">{me.cards.map((c: Card, i: number) => !c.dead && <button key={i} className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'lose', i })}>{RN[c.role]}</button>)}</div>
        </Section>
      )}
      {me.exch && (() => {
        const live = me.cards.filter((c: Card) => !c.dead)
        const pool: Role[] = [...live.map((c: Card) => c.role), ...me.exch]
        return (
          <Section title={`เลือกเก็บ ${live.length} ใบ`}>
            <div className="bg-pick">{pool.map((r, i) => <button key={i} className="chip" aria-pressed={keep.includes(i)} onClick={() => setKeep(k => k.includes(i) ? k.filter(x => x !== i) : [...k, i].slice(-live.length))}>{RN[r]}</button>)}</div>
            <button className="btn btn-pri" disabled={keep.length !== live.length} onClick={() => { act({ t: 'keep', keep }); setKeep([]) }}>ยืนยัน</button>
          </Section>
        )
      })()}
      {!myTurn && g.phase === 'turn' && <p className="muted">ตาของ {name(g.turn)}</p>}
      <p className="small muted">ผู้เล่น: {players.length} คน · ดยุก +3 / บล็อกช่วยเหลือ · มือสังหาร ลอบสังหาร · กัปตัน ขโมย / บล็อกขโมย · ทูต แลกการ์ด / บล็อกขโมย · เคาน์เตส บล็อกลอบสังหาร</p>
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone,
  howto: [
    'ทุกคนมีการ์ด 2 ใบ (ชีวิต 2) และ 2 เหรียญ ตาของตัวเองเลือกทำ 1 อย่าง',
    'อ้างตัวละครเพื่อใช้พลังได้แม้ไม่มีจริง ใครก็ท้าได้ ฝ่ายที่ผิดเสียการ์ด 1 ใบ',
    'ความช่วยเหลือต่างชาติ ใครก็บล็อกได้ · ลอบสังหารและขโมย บล็อกได้เฉพาะเป้าหมาย',
    'มี 10 เหรียญต้องรัฐประหาร คนสุดท้ายที่เหลือชนะ',
  ],
}
export default mod
