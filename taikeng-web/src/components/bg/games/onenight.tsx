'use client'
// หมาป่าคืนเดียว (One Night Ultimate Werewolf): one night of secret actions, one vote.
import { useState } from 'react'
import { HOST, nameOf, shuffled, topVoted, type Ctx, type GameLogic, type OptionDef } from '@/lib/bg/types'
import { Chip, Countdown, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

export type Role = 'doppel' | 'werewolf' | 'minion' | 'mason' | 'seer' | 'robber' | 'troublemaker' | 'drunk' | 'insomniac' | 'villager' | 'hunter' | 'tanner'
export const RN: Record<Role, string> = {
  doppel: 'Doppelganger', werewolf: 'Werewolf', minion: 'Minion', mason: 'Mason', seer: 'Seer', robber: 'Robber',
  troublemaker: 'Troublemaker', drunk: 'Drunk', insomniac: 'Insomniac', villager: 'Villager', hunter: 'Hunter', tanner: 'Tanner',
}
const RD: Record<Role, string> = {
  doppel: 'ดูการ์ดคนอื่น 1 ใบ แล้วกลายเป็นบทนั้น', werewolf: 'เห็นหมาป่าด้วยกัน ถ้าตัวเดียวดูการ์ดกลางได้ 1 ใบ', minion: 'รู้ว่าใครเป็นหมาป่า ชนะพร้อมหมาป่า',
  mason: 'เห็นช่างก่ออีกคน', seer: 'ดูการ์ดคนอื่น 1 ใบ หรือการ์ดกลาง 2 ใบ', robber: 'สลับการ์ดกับคนอื่นแล้วดูใบใหม่',
  troublemaker: 'สลับการ์ดของคนอื่น 2 คนโดยไม่ดู', drunk: 'สลับการ์ดตัวเองกับการ์ดกลางโดยไม่ดู', insomniac: 'ตื่นท้ายสุด ดูการ์ดตัวเอง',
  villager: 'ไม่มีพลังพิเศษ', hunter: 'ถ้าตาย คนที่คุณโหวตตายด้วย', tanner: 'ชนะเมื่อตัวเองตาย',
}
type Step = 'doppel' | 'doppelMinion' | 'werewolf' | 'minion' | 'mason' | 'seer' | 'robber' | 'troublemaker' | 'drunk' | 'insomniac' | 'doppelInsomniac'
const STEP_TEXT: Record<Step, string> = {
  doppel: 'ตัวเลียนแบบ ตื่น ดูการ์ดของคนอื่นหนึ่งใบ แล้วกลายเป็นบทนั้น', doppelMinion: 'ตัวเลียนแบบ ถ้าคุณกลายเป็นลูกสมุน ดูว่าใครเป็นหมาป่า',
  werewolf: 'มนุษย์หมาป่า ตื่น ดูหน้ากันและกัน', minion: 'ลูกสมุน ตื่น ดูว่าใครเป็นหมาป่า', mason: 'ช่างก่อ ตื่น ดูหน้ากันและกัน',
  seer: 'ผู้หยั่งรู้ ตื่น ดูการ์ดของคนอื่นหนึ่งใบ หรือการ์ดกลางสองใบ', robber: 'โจร ตื่น สลับการ์ดกับคนอื่น แล้วดูการ์ดใบใหม่',
  troublemaker: 'ตัวป่วน ตื่น สลับการ์ดของคนอื่นสองคน', drunk: 'คนเมา ตื่น สลับการ์ดของตัวเองกับการ์ดกลางหนึ่งใบ',
  insomniac: 'คนนอนไม่หลับ ตื่น ดูการ์ดของตัวเอง', doppelInsomniac: 'ตัวเลียนแบบ ถ้าคุณกลายเป็นคนนอนไม่หลับ ดูการ์ดของตัวเอง',
}
const ORDER: Step[] = ['doppel', 'doppelMinion', 'werewolf', 'minion', 'mason', 'seer', 'robber', 'troublemaker', 'drunk', 'insomniac', 'doppelInsomniac']

type Card = { role: Role; as?: Role }
type S = {
  ids: string[]
  cards: Card[]
  orig: Record<string, Role>
  deckRoles: Role[]
  steps: Step[]
  step: number
  until: number
  secs: number
  talk: number
  phase: 'night' | 'day' | 'vote' | 'end'
  done: Record<string, boolean>
  info: Record<string, string[]>
  dopAs: Role | null
  votes: Record<string, string>
  dead: string[]
  winners: string[]
  why: string
  log: string[]
}
const eff = (c: Card): Role => c.as ?? c.role
const seat = (s: S, id: string) => s.ids.indexOf(id)
const roleAt = (s: S, i: number) => eff(s.cards[i])
const posName = (s: S, ctx: Ctx, i: number) => (i < s.ids.length ? nameOf(ctx, s.ids[i]) : 'การ์ดกลาง ' + (i - s.ids.length + 1))

/** who acts on a step, by their starting card (doppel by the role it copied) */
function actors(s: S, st: Step): string[] {
  const by = (r: Role) => s.ids.filter(id => s.orig[id] === r)
  const dop = by('doppel')
  switch (st) {
    case 'doppel': return dop
    case 'doppelMinion': return s.dopAs === 'minion' ? dop : []
    case 'werewolf': return [...by('werewolf'), ...(s.dopAs === 'werewolf' ? dop : [])]
    case 'mason': return [...by('mason'), ...(s.dopAs === 'mason' ? dop : [])]
    case 'doppelInsomniac': return s.dopAs === 'insomniac' ? dop : []
    default: return by(st as Role)
  }
}
const wolvesSeen = (s: S) => [...s.ids.filter(id => s.orig[id] === 'werewolf'), ...(s.dopAs === 'werewolf' ? s.ids.filter(id => s.orig[id] === 'doppel') : [])]

function enterStep(s: S, ctx: Ctx) {
  const st = s.steps[s.step]
  s.done = {}
  s.until = ctx.now + s.secs * 1000 * (st === 'doppel' ? 2 : 1)
  const add = (id: string, t: string) => (s.info[id] ??= []).push(t)
  if (st === 'werewolf') {
    const w = actors(s, st)
    for (const id of w) add(id, w.length > 1 ? 'หมาป่า: ' + w.filter(x => x !== id).map(x => nameOf(ctx, x)).join(', ') : 'คุณเป็นหมาป่าตัวเดียว ดูการ์ดกลางได้ 1 ใบ')
  }
  if (st === 'minion' || st === 'doppelMinion') {
    const w = wolvesSeen(s)
    for (const id of actors(s, st)) add(id, w.length ? 'หมาป่าคือ: ' + w.map(x => nameOf(ctx, x)).join(', ') : 'ไม่มีหมาป่าในผู้เล่น')
  }
  if (st === 'mason') {
    const m = actors(s, st)
    for (const id of m) add(id, m.length > 1 ? 'ช่างก่ออีกคน: ' + m.filter(x => x !== id).map(x => nameOf(ctx, x)).join(', ') : 'ช่างก่ออีกใบอยู่กลางโต๊ะ')
  }
  if (st === 'insomniac' || st === 'doppelInsomniac') for (const id of actors(s, st)) add(id, 'ตอนนี้การ์ดของคุณคือ ' + RN[roleAt(s, seat(s, id))])
}

function nextStep(s: S, ctx: Ctx) {
  s.step++
  if (s.step >= s.steps.length) { s.phase = 'day'; s.until = ctx.now + s.talk * 60e3; return }
  enterStep(s, ctx)
}

function finish(s: S, ctx: Ctx) {
  const { counts, max, top } = topVoted(s.votes)
  const dead = new Set(max > 1 ? top : [])
  let grew = true
  while (grew) {
    grew = false
    for (const id of [...dead]) {
      const t = s.votes[id]
      if (roleAt(s, seat(s, id)) === 'hunter' && t && !dead.has(t)) { dead.add(t); grew = true; s.log.push(`${nameOf(ctx, id)} เป็นนายพราน พา ${nameOf(ctx, t)} ตายด้วย`) }
    }
  }
  s.dead = [...dead]
  const r = (id: string) => roleAt(s, seat(s, id))
  const wolves = s.ids.filter(id => r(id) === 'werewolf')
  const wolfDied = s.dead.some(id => r(id) === 'werewolf')
  const tannerDied = s.dead.some(id => r(id) === 'tanner')
  const villageWin = wolfDied || (wolves.length === 0 && s.dead.length === 0)
  const wolfWin = wolves.length > 0 && !wolfDied && !tannerDied
  const minionNoWolf = wolves.length === 0 && s.dead.some(id => r(id) !== 'minion' && r(id) !== 'tanner')
  s.winners = s.ids.filter(id => {
    const x = r(id)
    if (x === 'tanner') return s.dead.includes(id)
    if (x === 'werewolf') return wolfWin
    if (x === 'minion') return wolves.length ? wolfWin : minionNoWolf
    return villageWin
  })
  s.why = [
    villageWin && 'หมู่บ้านชนะ',
    wolfWin && 'หมาป่าชนะ',
    tannerDied && 'คนอยากตายชนะ',
    wolves.length === 0 && minionNoWolf && 'ลูกสมุนชนะ',
  ].filter(Boolean).join(' · ') || 'ไม่มีฝ่ายไหนชนะ'
  s.log.push('ผลโหวต: ' + Object.entries(counts).map(([k, v]) => `${nameOf(ctx, k)} ${v}`).join(', '))
  s.phase = 'end'
  s.until = 0
}

const SPECIAL: Role[] = ['seer', 'robber', 'troublemaker', 'drunk', 'insomniac', 'minion', 'mason', 'hunter', 'tanner', 'doppel']
const DEF_ON: Record<string, number> = { seer: 3, robber: 3, troublemaker: 3, drunk: 6, insomniac: 6, minion: 7, mason: 8, hunter: 9, tanner: 10, doppel: 99 }
const options: OptionDef[] = [
  { key: 'werewolf', label: 'จำนวนหมาป่า', type: 'num', def: 2, min: 1, max: 2 },
  ...SPECIAL.map(r => ({ key: r, label: RN[r] + (r === 'mason' ? ' (2 ใบ)' : ''), type: 'bool' as const, def: false, hint: RD[r] })),
  { key: 'secs', label: 'วินาทีต่อบทตอนกลางคืน', type: 'num', def: 10, min: 6, max: 30 },
  { key: 'talk', label: 'เวลาคุยกลางวัน (นาที)', type: 'num', def: 5, min: 1, max: 10 },
]
// defaults depend on player count: switch on the roles a group of that size usually adds
for (const o of options) if (o.type === 'bool') (o as any).def = (n: number) => n >= (DEF_ON[o.key] ?? 99)

function roleList(n: number, o: Record<string, any>): Role[] {
  const list: Role[] = Array(o.werewolf ?? 2).fill('werewolf')
  for (const r of SPECIAL) if (o[r]) list.push(...(r === 'mason' ? (['mason', 'mason'] as Role[]) : [r]))
  while (list.length < n + 3) list.push('villager')
  return list
}

const logic: GameLogic<S> = {
  id: 'onenight', title: 'ราตรีเดียวล่าอสูรหมาป่า', icon: 'flame', min: 3, max: 10,
  blurb: 'คืนเดียวจบ ทุกคนได้บทลับ กลางคืนบางบทสลับการ์ดกันไปมา กลางวันคุยแล้วโหวตพร้อมกันครั้งเดียว',
  options: options.map(o => (o.type === 'bool' ? { ...o, def: (o as any).def } : o)) as any,
  check(n, o) {
    const sp = (o.werewolf ?? 2) + SPECIAL.filter(r => o[r]).reduce((a, r) => a + (r === 'mason' ? 2 : 1), 0)
    return sp > n + 3 ? `บทพิเศษ ${sp} ใบ เกินจำนวนการ์ด ${n + 3} ใบ (ผู้เล่น + 3)` : null
  },
  setup(players, o, _d, ctx) {
    const ids = players.map(p => p.id)
    const roles = shuffled(roleList(ids.length, o), ctx.rnd)
    const cards: Card[] = roles.map(role => ({ role }))
    const orig = Object.fromEntries(ids.map((id, i) => [id, roles[i]])) as Record<string, Role>
    const inDeck = new Set(roles)
    const steps = ORDER.filter(st => {
      if (st === 'doppelMinion' || st === 'doppelInsomniac') return inDeck.has('doppel') && inDeck.has(st === 'doppelMinion' ? 'minion' : 'insomniac')
      return inDeck.has(st as Role)
    })
    const s: S = {
      ids, cards, orig, deckRoles: roleList(ids.length, o), steps, step: 0, until: 0, secs: o.secs ?? 10, talk: o.talk ?? 5,
      phase: 'night', done: {}, info: {}, dopAs: null, votes: {}, dead: [], winners: [], why: '', log: [],
    }
    if (steps.length) enterStep(s, ctx)
    else { s.phase = 'day'; s.until = ctx.now + s.talk * 60e3 }
    return s
  },
  tick(s, ctx) {
    if (s.phase === 'night' && ctx.now >= s.until) { nextStep(s, ctx); return true }
    if (s.phase === 'day' && ctx.now >= s.until) { s.phase = 'vote'; s.until = 0; return true }
    return false
  },
  act(s, by, a, ctx) {
    if (a.t === 'skip' && by === HOST) {
      if (s.phase === 'day') { s.phase = 'vote'; s.until = 0; return }
      if (s.phase === 'vote') { finish(s, ctx); return }
      return 'ข้ามไม่ได้ตอนนี้'
    }
    if (a.t === 'vote') {
      if (s.phase !== 'vote') return 'ยังไม่ถึงเวลาโหวต'
      if (a.id === by || !s.ids.includes(a.id)) return 'เลือกคนอื่น'
      s.votes[by] = a.id
      if (s.ids.every(id => id in s.votes)) finish(s, ctx)
      return
    }
    if (s.phase !== 'night') return 'ไม่ใช่ช่วงกลางคืน'
    const st = s.steps[s.step]
    if (!actors(s, st).includes(by)) return 'ยังไม่ถึงตาคุณ'
    if (s.done[by]) return 'คุณทำไปแล้ว'
    const add = (t: string) => (s.info[by] ??= []).push(t)
    const me = seat(s, by)
    const n = s.ids.length
    const player = (id: string) => { const i = seat(s, id); if (i < 0 || id === by) throw 0; return i }
    const center = (k: number) => { if (!(k >= 0 && k < 3)) throw 0; return n + k }
    try {
      let role: Role | null = st === 'doppel' ? null : (st as Role)
      if (st === 'doppel') {
        if (!s.dopAs) {
          const i = player(a.id)
          s.dopAs = roleAt(s, i)
          s.cards[me].as = s.dopAs
          add(`คุณดูการ์ด ${nameOf(ctx, a.id)}: ${RN[s.dopAs]} ตอนนี้คุณคือ${RN[s.dopAs]}`)
          if (!['seer', 'robber', 'troublemaker', 'drunk'].includes(s.dopAs)) { s.done[by] = true }
          return
        }
        role = s.dopAs
      }
      if (st === 'werewolf') {
        if (actors(s, st).length !== 1) return 'มีหมาป่ามากกว่า 1 ตัว ไม่ต้องดูการ์ดกลาง'
        const i = center(Number(a.k)); add(`การ์ดกลางใบที่ ${a.k + 1}: ${RN[roleAt(s, i)]}`)
      } else if (role === 'seer') {
        if (a.id) { const i = player(a.id); add(`การ์ดของ ${nameOf(ctx, a.id)}: ${RN[roleAt(s, i)]}`) }
        else {
          const ks: number[] = a.ks ?? []
          if (ks.length !== 2 || ks[0] === ks[1]) return 'เลือกการ์ดกลาง 2 ใบ'
          for (const k of ks) add(`การ์ดกลางใบที่ ${k + 1}: ${RN[roleAt(s, center(k))]}`)
        }
      } else if (role === 'robber') {
        const i = player(a.id)
        ;[s.cards[me], s.cards[i]] = [s.cards[i], s.cards[me]]
        add(`คุณขโมยการ์ดของ ${nameOf(ctx, a.id)} ตอนนี้คุณคือ${RN[roleAt(s, me)]}`)
      } else if (role === 'troublemaker') {
        const [x, y] = [player(a.ids?.[0]), player(a.ids?.[1])]
        if (x === y) return 'เลือก 2 คนที่ต่างกัน'
        ;[s.cards[x], s.cards[y]] = [s.cards[y], s.cards[x]]
        add(`คุณสลับการ์ดของ ${posName(s, ctx, x)} กับ ${posName(s, ctx, y)}`)
      } else if (role === 'drunk') {
        const i = center(Number(a.k))
        ;[s.cards[me], s.cards[i]] = [s.cards[i], s.cards[me]]
        add(`คุณสลับการ์ดกับการ์ดกลางใบที่ ${a.k + 1} (ไม่รู้ว่าเป็นอะไร)`)
      } else return 'บทนี้ไม่มีอะไรต้องกด'
      s.done[by] = true
    } catch { return 'เลือกไม่ถูกต้อง' }
  },
  pub(s, ctx) {
    const st = s.phase === 'night' ? s.steps[s.step] : null
    const end = s.phase === 'end'
    return {
      phase: s.phase, step: st, stepText: st ? STEP_TEXT[st] : '', stepNo: s.step, until: s.until, ids: s.ids,
      deck: s.deckRoles, voted: Object.keys(s.votes), votes: end ? s.votes : null, dead: s.dead, winners: s.winners, why: s.why,
      final: end ? s.ids.map(id => ({ id, start: s.orig[id], now: roleAt(s, seat(s, id)) })) : null,
      center: end ? s.cards.slice(s.ids.length).map(eff) : null, log: s.log, n: ctx.players.length,
    }
  },
  priv(s, pid) {
    const st = s.phase === 'night' ? s.steps[s.step] : null
    const mine = !!st && actors(s, st).includes(pid) && !s.done[pid]
    const r = st === 'doppel' && s.dopAs ? s.dopAs : st
    return {
      start: s.orig[pid], info: s.info[pid] ?? [], turn: mine ? r : null, lone: st === 'werewolf' && actors(s, st).length === 1,
      dopPick: st === 'doppel' && !s.dopAs,
    }
  },
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const { players } = useUi()
  if (g.phase === 'end') {
    return (
      <div className="bg-stage center">
        <h1 className="h1">{g.why}</h1>
        <div className="ww-cards">
          {g.final.map((f: any) => (
            <div key={f.id} className={'ww-card' + (g.dead.includes(f.id) ? ' dead' : '') + (g.winners.includes(f.id) ? ' win' : '')}>
              <b>{name(f.id)}</b><span>{RN[f.now as Role]}</span>{f.start !== f.now && <small className="muted">เริ่ม: {RN[f.start as Role]}</small>}
              <small>{g.dead.includes(f.id) ? 'ตาย' : ''} โหวต {name(g.votes[f.id])}</small>
            </div>
          ))}
        </div>
        <p className="muted">การ์ดกลาง: {g.center.map((r: Role) => RN[r]).join(', ')}</p>
        <Log lines={g.log} />
      </div>
    )
  }
  return (
    <div className="bg-stage center ww-night">
      {g.phase === 'night' && <>
        <p className="muted">กลางคืน · ทุกคนหลับตา คว่ำมือถือไว้ถ้าไม่ถึงตา</p>
        <h1 className="h1">{g.stepText}</h1>
        <Countdown until={g.until} big />
      </>}
      {g.phase === 'day' && <>
        <h1 className="h1">กลางวัน คุยหาหมาป่า</h1>
        <Countdown until={g.until} big />
        <button className="btn btn-sec" onClick={() => host({ t: 'skip' })}>โหวตเลย</button>
      </>}
      {g.phase === 'vote' && <>
        <h1 className="h1">โหวตบนมือถือพร้อมกัน</h1>
        <div className="bg-chips">{players.map(p => <Chip key={p.id} id={p.id} tone={g.voted.includes(p.id) ? 'ok' : 'dim'} />)}</div>
        <button className="btn btn-ghost" onClick={() => host({ t: 'skip' })}>ปิดโหวต</button>
      </>}
      <p className="small muted">บทในเกม: {g.deck.map((r: Role) => RN[r]).join(', ')}</p>
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  const [pk, setPk] = useState<string[]>([])
  const [ks, setKs] = useState<number[]>([])
  const others = players.filter(p => p.id !== myId).map(p => p.id)
  const t = me.turn as Role | 'werewolf' | null
  const Center = ({ n, onDone }: { n: number; onDone: (k: number[]) => void }) => (
    <>
      <div className="bg-row">{[0, 1, 2].map(k => <button key={k} className="btn btn-sec grow" aria-pressed={ks.includes(k)} onClick={() => setKs(x => x.includes(k) ? x.filter(y => y !== k) : [...x, k].slice(-n))}>กลาง {k + 1}</button>)}</div>
      <button className="btn btn-pri" disabled={ks.length !== n} onClick={() => { onDone(ks); setKs([]) }}>ยืนยัน</button>
    </>
  )
  return (
    <div className="bg-stack">
      <Hold label="กดค้างเพื่อดูบทเริ่มต้น">
        <span className="ww-role"><b>{RN[me.start as Role]}</b><small>{RD[me.start as Role]}</small></span>
        {me.info.map((x: string, i: number) => <p key={i} className="small">{x}</p>)}
      </Hold>
      {g.phase === 'night' && (
        <Section title={t ? 'ถึงตาคุณแล้ว' : 'กลางคืน'}>
          {!t && <p className="muted">หลับตาไว้ รอจนกว่าจะถึงตา (จอนี้หน้าตาเหมือนกันทุกเครื่อง)</p>}
          {t && me.dopPick && <><p>เลือกดูการ์ดของคนอื่น 1 คน</p><PickPlayer ids={others} onPick={id => act({ id })} /></>}
          {t === 'werewolf' && (me.lone ? <><p>คุณเป็นหมาป่าตัวเดียว ดูการ์ดกลางได้ 1 ใบ</p><Center n={1} onDone={k => act({ k: k[0] })} /></> : <p>ดูรายชื่อหมาป่าในบทของคุณ (กดค้างด้านบน)</p>)}
          {t === 'seer' && !me.dopPick && <>
            <p>ดูการ์ดคนอื่น 1 คน</p><PickPlayer ids={others} onPick={id => act({ id })} />
            <p>หรือการ์ดกลาง 2 ใบ</p><Center n={2} onDone={k => act({ ks: k })} />
          </>}
          {t === 'robber' && !me.dopPick && <><p>เลือกคนที่จะสลับการ์ดด้วย</p><PickPlayer ids={others} onPick={id => act({ id })} /></>}
          {t === 'troublemaker' && !me.dopPick && <>
            <p>เลือก 2 คนที่จะสลับการ์ดกัน</p>
            <PickPlayer ids={others} picked={pk} onPick={id => setPk(x => x.includes(id) ? x.filter(y => y !== id) : [...x, id].slice(-2))} />
            <button className="btn btn-pri" disabled={pk.length !== 2} onClick={() => { act({ ids: pk }); setPk([]) }}>สลับ</button>
          </>}
          {t === 'drunk' && !me.dopPick && <><p>เลือกการ์ดกลางที่จะสลับ</p><Center n={1} onDone={k => act({ k: k[0] })} /></>}
          {t && ['minion', 'mason', 'insomniac', 'doppelMinion', 'doppelInsomniac'].includes(t) && <p>ดูข้อมูลในบทของคุณ (กดค้างด้านบน)</p>}
        </Section>
      )}
      {g.phase === 'day' && <Section title={<>กลางวัน <Countdown until={g.until} /></>}><p className="muted">คุยกัน อ้างบทอะไรก็ได้ แต่ห้ามโชว์จอ</p></Section>}
      {g.phase === 'vote' && (
        <Section title="โหวตคนที่จะให้ตาย">
          {g.voted.includes(myId) ? <p className="muted">โหวตแล้ว รอคนอื่น</p> : <PickPlayer ids={others} onPick={id => act({ t: 'vote', id })} />}
        </Section>
      )}
      {g.phase === 'end' && <Section title={g.why}><p>{g.winners.includes(myId) ? 'คุณชนะ' : 'คุณแพ้'} · การ์ดสุดท้ายของคุณ: {RN[g.final.find((f: any) => f.id === myId)?.now as Role]}</p><p className="small muted">ตาย: {g.dead.map(name).join(', ') || 'ไม่มี'}</p></Section>}
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, look: true,
  narrate: g =>
    g.phase === 'night' ? (g.stepNo === 0 ? 'ราตรีมาเยือน ทุกคนหลับตา ' : '') + g.stepText
    : g.phase === 'day' ? 'ทุกคนตื่น คุยกันหาหมาป่า อ้างบทอะไรก็ได้'
    : g.phase === 'vote' ? 'หมดเวลาคุย ทุกคนโหวตคนที่จะให้ตาย บนมือถือ'
    : g.phase === 'end' ? 'จบเกม ' + g.why : '',
  howto: [
    'การ์ดมีมากกว่าผู้เล่น 3 ใบ วางกลางโต๊ะ ทุกคนได้บทลับ 1 ใบ',
    'กลางคืนจอกลางเรียกทีละบท คนที่ถึงตาทำบนมือถือ บางบทสลับการ์ดคนอื่นได้',
    'กลางวันคุยกัน แล้วโหวตพร้อมกันครั้งเดียว ได้มากสุด (เกิน 1 เสียง) ตาย',
    'หมาป่าตายอย่างน้อย 1 ตัว หมู่บ้านชนะ · คนอยากตายชนะเมื่อตัวเองตาย',
  ],
}
export default mod
