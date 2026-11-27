'use client'
// กุหลาบกับดาบ (Blades & Rose): the rose faction sends buds to the altar, the blades try to kill them.
import { useState } from 'react'
import { HOST, nameOf, pickOne, shuffled, type Ctx, type GameLogic } from '@/lib/bg/types'
import { Chip, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type C = 'rose' | 'bishop' | 'believer' | 'great' | 'double' | 'dark' | 'ghost'
const CN: Record<C, string> = { rose: 'White Rose', bishop: 'Bishop', believer: 'Believer', great: 'Great Blade', double: 'Twin Daggers', dark: 'Dark Dagger', ghost: 'Ghost' }
const BLADE: C[] = ['great', 'double', 'dark']
const BUD: C[] = ['bishop', 'believer']
const cls = (c: C) => (BLADE.includes(c) ? 'blade' : c === 'ghost' ? 'ghost' : 'rose')
const TABLE: Record<number, [number, number, number, number, number, number]> = {
  5: [1, 1, 1, 0, 1, 1], 6: [1, 1, 2, 0, 1, 1], 7: [1, 1, 2, 1, 1, 1], 8: [1, 1, 3, 1, 1, 1], 9: [1, 1, 3, 2, 1, 1], 10: [1, 1, 4, 2, 1, 1],
}
const SPELL: Record<number, string> = {
  1: 'บังคับลง: ผู้เล่นอื่นที่ยังมีการ์ด 1 คนต้องลงการ์ด', 2: 'เปิดไม่สับ: ทุกคนรู้ว่าใครลงอะไร', 3: 'ดึงจากขวา: สุ่มการ์ดคนทางขวาเป็นการ์ดที่เขาลง',
  4: 'ดึงจากซ้าย: สุ่มการ์ดคนทางซ้ายเป็นการ์ดที่เขาลง', 5: 'ผูกคู่: เลือก 2 คน คนแรกลง คนหลังต้องลง คนแรกไม่ลง คนหลังลงไม่ได้',
  6: 'ตัดสินใจท้ายสุด: ผู้ใช้เวทเป็นคนสุดท้าย', 7: 'ยัดผี: ผู้เล่นอื่น 1 คนรับการ์ดผีเข้ามือ', 8: 'ซ้ายขวาต้องลง: คนซ้ายและขวาต้องลงการ์ด',
  9: 'ราตรีมาเยือน: มีดมืดรู้ว่าใครคือกุหลาบขาวกับบิชอป (ไม่รู้ว่าใครเป็นใคร)', 10: 'สลับการ์ด: หลังทุกคนลงครบ ให้ผู้เล่นอื่นสลับการ์ดที่ลงกับใบในมือ (เลือกไม่ใช้ได้)',
  11: 'แอบดู: สุ่มดูการ์ด 1 ใบในมือผู้เล่นคนหนึ่ง', 12: 'บังคับลง: เหมือนเวทที่ 1',
}

type S = {
  ids: string[]
  role: Record<string, C>
  side: Record<string, 'rose' | 'blade'>
  hand: Record<string, C[]>
  crystal: Record<string, number | null>
  coin: string
  phase: 'give' | 'spell' | 'play' | 'spell10' | 'swap10' | 'result' | 'end'
  user: string | null
  spell: number | null
  order: string[]
  turn: number
  plays: Record<string, C | null>
  forced: Record<string, 'must' | 'cannot'>
  bind: [string, string] | null
  swapT: string | null
  reveal: { c: C; by?: string }[]
  sanctuary: boolean
  sacrifice: number
  death: number
  save: number
  kill: number
  round: number
  info: Record<string, string[]>
  winner: '' | 'rose' | 'blade'
  why: string
  log: string[]
}
const nn = (s: S) => s.ids.length
const at = (s: S, i: number) => s.ids[(i + nn(s)) % nn(s)]
const leftOf = (s: S, id: string) => at(s, s.ids.indexOf(id) + 1)
const rightOf = (s: S, id: string) => at(s, s.ids.indexOf(id) - 1)
const withCards = (s: S) => s.ids.filter(id => s.hand[id].length > 0)
const say = (s: S, id: string, t: string) => (s.info[id] ??= []).push(t)

function randomPlay(s: S, id: string, ctx: Ctx) {
  const h = s.hand[id]
  if (!h.length) return
  const i = Math.floor(ctx.rnd() * h.length)
  s.plays[id] = h.splice(i, 1)[0]
}

function startPlay(s: S, ctx: Ctx) {
  const u = s.user!
  const i = s.ids.indexOf(u)
  const order = Array.from({ length: nn(s) }, (_, k) => at(s, i + k))
  s.order = s.spell === 6 ? [...order.slice(1), u] : order
  s.turn = 0
  s.phase = 'play'
  advance(s, ctx)
}

/** skip players who have already played, can't play or have no cards */
function advance(s: S, ctx: Ctx) {
  while (s.turn < s.order.length) {
    const id = s.order[s.turn]
    if (id in s.plays) { s.turn++; continue }
    if (!s.hand[id].length || s.forced[id] === 'cannot') { s.plays[id] = null; s.turn++; continue }
    return
  }
  if (s.spell === 10 && s.user) { s.phase = 'spell10'; return }
  resolve(s, ctx)
}

function resolve(s: S, ctx: Ctx) {
  const played = s.order.filter(id => s.plays[id]).map(id => ({ c: s.plays[id] as C, by: id }))
  s.reveal = s.spell === 2 ? played : shuffled(played.map(p => ({ c: p.c })), ctx.rnd)
  const cards = played.map(p => p.c)
  const blades = cards.some(c => BLADE.includes(c))
  const buds = cards.filter(c => BUD.includes(c)).length
  s.round++
  if (cards.includes('rose') && blades) { s.log.push(`รอบ ${s.round}: กุหลาบขาวเจอฝ่ายดาบ`); return over(s, 'blade', 'กุหลาบขาวถูกฆ่า') }
  if (blades) { s.death += buds; s.log.push(`รอบ ${s.round}: มีฝ่ายดาบ ดอกตูมตาย ${buds}`) }
  else {
    s.sacrifice += buds
    if (cards.includes('rose')) s.sanctuary = true
    s.log.push(`รอบ ${s.round}: ไม่มีฝ่ายดาบ ดอกตูมถึงแท่นบูชา ${buds}${cards.includes('rose') ? ' กุหลาบขาวถึงวิหาร' : ''}`)
  }
  if (s.death >= s.kill) return over(s, 'blade', `ดอกตูมตายครบ ${s.kill}`)
  if (s.sanctuary && s.sacrifice >= s.save) return over(s, 'rose', 'กุหลาบขาวถึงวิหารและดอกตูมครบ')
  if (s.ids.every(id => s.crystal[id] == null)) {
    const holding = s.ids.some(id => s.side[id] === 'rose' && s.hand[id].some(c => c === 'rose' || BUD.includes(c)))
    return holding ? over(s, 'blade', 'คริสตัลหมด ฝ่ายกุหลาบยังลงการ์ดฝ่ายตัวเองไม่หมด') : over(s, 'rose', 'คริสตัลหมด ฝ่ายกุหลาบลงการ์ดครบ')
  }
  s.phase = 'result'
}
function over(s: S, w: 'rose' | 'blade', why: string) { s.winner = w; s.why = why; s.phase = 'result' }

const logic: GameLogic<S> = {
  id: 'blades', title: 'ศึกบุปผาซ่อนคมดาบ', icon: 'swords', min: 5, max: 10,
  blurb: 'ฝ่ายกุหลาบต้องส่งดอกตูมไปแท่นบูชาและพากุหลาบขาวถึงวิหาร ฝ่ายดาบแฝงตัวลงการ์ดฆ่า ทุกรอบมีเวทคริสตัลป่วนเกม',
  options: [
    { key: 'save', label: 'ดอกตูมถึงแท่นบูชาที่ต้องการ', type: 'num', def: n => (n <= 5 ? 3 : n <= 7 ? 4 : 5), min: 1, max: 9, hint: '5 คน = 3 จากคู่มือ จำนวนอื่นยังไม่ยืนยัน' },
    { key: 'kill', label: 'ดอกตูมตายที่ฝ่ายดาบต้องการ', type: 'num', def: n => (n <= 5 ? 4 : n <= 7 ? 5 : 6), min: 1, max: 9, hint: '5 คน = 4 จากคู่มือ จำนวนอื่นยังไม่ยืนยัน' },
  ],
  setup(players, o, _d, ctx) {
    const ids = players.map(p => p.id)
    const [r, b, bel, g, d, dk] = TABLE[ids.length]
    const deck = shuffled<C>([...Array(r).fill('rose'), ...Array(b).fill('bishop'), ...Array(bel).fill('believer'), ...Array(g).fill('great'), ...Array(d).fill('double'), ...Array(dk).fill('dark')], ctx.rnd)
    const crystals = shuffled(Array.from({ length: 12 }, (_, i) => i + 1), ctx.rnd)
    const s: S = {
      ids, role: {}, side: {}, hand: {}, crystal: {}, coin: pickOne(ids, ctx.rnd), phase: 'give', user: null, spell: null, order: [], turn: 0,
      plays: {}, forced: {}, bind: null, swapT: null, reveal: [], sanctuary: false, sacrifice: 0, death: 0, save: o.save ?? 3, kill: o.kill ?? 4,
      round: 0, info: {}, winner: '', why: '', log: [],
    }
    ids.forEach((id, i) => {
      const c = deck[i]
      s.role[id] = c
      s.side[id] = BLADE.includes(c) ? 'blade' : 'rose'
      s.hand[id] = c === 'double' ? ['double', 'believer', 'double'] : ['ghost', 'believer', c]
      s.crystal[id] = crystals[i]
    })
    const eyes = ids.filter(id => ['rose', 'bishop', 'double', 'great'].includes(s.role[id]))
    for (const id of eyes) say(s, id, 'คืนแรก คนที่ลืมตาพร้อมคุณ: ' + (eyes.filter(x => x !== id).map(x => nameOf(ctx, x)).join(', ') || 'ไม่มี'))
    if (s.role[ids.find(id => s.role[id] === 'double') ?? ''] === 'double') say(s, ids.find(id => s.role[id] === 'double')!, 'คุณสลับการ์ดผีกับมีดคู่กลางโต๊ะแล้ว')
    return s
  },
  act(s, by, a, ctx) {
    if (s.phase === 'end') return 'เกมจบแล้ว'
    if (a.t === 'next' && s.phase === 'result' && (by === HOST || by === s.coin)) {
      if (s.winner) { s.phase = 'end'; return }
      s.phase = 'give'; s.plays = {}; s.forced = {}; s.bind = null; s.spell = null; s.user = null; s.reveal = []; return
    }
    if (a.t === 'give') {
      if (s.phase !== 'give' || by !== s.coin) return 'คุณไม่ได้ถือเหรียญ'
      const others = s.ids.filter(id => id !== by && s.crystal[id] != null)
      const ok = others.length ? others.includes(a.id) : a.id === by && s.crystal[by] != null
      if (!ok) return 'ยกเหรียญให้ผู้เล่นคนอื่นที่ยังมีคริสตัล'
      const u = a.id as string
      s.user = u; s.coin = u; s.spell = s.crystal[u]; s.crystal[u] = null
      s.log.push(`${nameOf(ctx, by)} ยกเหรียญให้ ${nameOf(ctx, u)} · คริสตัล ${s.spell}: ${SPELL[s.spell!].split(':')[0]}`)
      const sp = s.spell!
      if (sp === 3) randomPlay(s, rightOf(s, u), ctx)
      if (sp === 4) randomPlay(s, leftOf(s, u), ctx)
      if (sp === 8) for (const id of [leftOf(s, u), rightOf(s, u)]) if (id !== u) s.forced[id] = 'must'
      if (sp === 9) {
        const dark = s.ids.filter(id => s.role[id] === 'dark')
        const rb = s.ids.filter(id => s.role[id] === 'rose' || s.role[id] === 'bishop').map(id => nameOf(ctx, id))
        for (const id of dark) say(s, id, `รอบ ${s.round + 1}: กุหลาบขาวกับบิชอปคือ ${rb.join(', ')} (ไม่รู้ว่าใครเป็นใคร)`)
      }
      if ([1, 5, 7, 11, 12].includes(sp)) { s.phase = 'spell'; return }
      startPlay(s, ctx); return
    }
    if (a.t === 'spell' && s.phase === 'spell' && by === s.user) {
      const sp = s.spell!
      const ok = (id: string, needCards = true) => s.ids.includes(id) && (!needCards || s.hand[id].length > 0)
      if (sp === 1 || sp === 12) { if (a.id === by || !ok(a.id)) return 'เลือกผู้เล่นอื่นที่ยังมีการ์ด'; s.forced[a.id] = 'must' }
      if (sp === 7) { if (a.id === by || !ok(a.id, false)) return 'เลือกผู้เล่นอื่น'; s.hand[a.id].push('ghost'); s.log.push(`${nameOf(ctx, a.id)} ได้การ์ดผีเพิ่ม`) }
      if (sp === 11) { if (!ok(a.id)) return 'เลือกคนที่ยังมีการ์ด'; say(s, by, `รอบ ${s.round + 1}: แอบดูมือ ${nameOf(ctx, a.id)} เห็น${CN[pickOne(s.hand[a.id], ctx.rnd)]}`) }
      if (sp === 5) {
        const two: string[] = a.ids ?? []
        if (withCards(s).length < 2) { startPlay(s, ctx); return }
        if (two.length !== 2 || two[0] === two[1] || !two.every(id => ok(id))) return 'เลือก 2 คนที่ยังมีการ์ด'
        const i = s.ids.indexOf(by)
        const pos = (id: string) => (s.ids.indexOf(id) - i + nn(s)) % nn(s)
        s.bind = (pos(two[0]) <= pos(two[1]) ? [two[0], two[1]] : [two[1], two[0]]) as [string, string]
      }
      startPlay(s, ctx); return
    }
    if (a.t === 'play') {
      if (s.phase !== 'play' || s.order[s.turn] !== by) return 'ยังไม่ถึงตาคุณ'
      const h = s.hand[by]
      if (a.i == null) {
        if (s.forced[by] === 'must') return 'รอบนี้คุณต้องลงการ์ด'
        s.plays[by] = null
      } else {
        const i = Number(a.i)
        if (!(i >= 0 && i < h.length)) return 'เลือกการ์ดในมือ'
        s.plays[by] = h.splice(i, 1)[0]
      }
      if (s.bind && s.bind[0] === by) s.forced[s.bind[1]] = s.plays[by] ? 'must' : 'cannot'
      s.turn++; advance(s, ctx); return
    }
    if (a.t === 'swap' && s.phase === 'spell10' && by === s.user) {
      if (a.id == null) { resolve(s, ctx); return }
      if (a.id === by || !s.plays[a.id] || !s.hand[a.id]?.length) return 'เลือกคนที่ลงการ์ดและยังมีการ์ดในมือ'
      if (s.hand[a.id].length === 1) { swap10(s, a.id, 0); resolve(s, ctx); return }
      s.swapT = a.id; s.phase = 'swap10'; return
    }
    if (a.t === 'swapPick' && s.phase === 'swap10' && by === s.swapT) {
      const i = Number(a.i)
      if (!(i >= 0 && i < s.hand[by].length)) return 'เลือกการ์ดในมือ'
      swap10(s, by, i); resolve(s, ctx); return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s) {
    const end = s.phase === 'end'
    return {
      ids: s.ids, coin: s.coin, phase: s.phase, user: s.user, spell: s.spell, spellText: s.spell ? SPELL[s.spell] : '', order: s.order,
      turn: s.order[s.turn] ?? null, played: Object.fromEntries(Object.entries(s.plays).map(([k, v]) => [k, v ? 1 : 0])),
      counts: Object.fromEntries(s.ids.map(id => [id, s.hand[id].length])), crystals: Object.fromEntries(s.ids.map(id => [id, s.crystal[id] != null])),
      forced: s.forced, bind: s.bind, reveal: s.reveal, sanctuary: s.sanctuary, sacrifice: s.sacrifice, death: s.death, save: s.save, kill: s.kill,
      round: s.round, winner: s.winner, why: s.why, log: s.log,
      swapT: s.swapT, roles: end || s.winner ? s.role : null,
    }
  },
  priv: (s, pid) => ({ role: s.role[pid], side: s.side[pid], hand: s.hand[pid], crystal: s.crystal[pid], info: s.info[pid] ?? [], played: s.plays[pid] ?? null }),
}

function swap10(s: S, id: string, i: number) {
  const h = s.hand[id]
  const old = s.plays[id] as C
  s.plays[id] = h[i]
  h[i] = old
}

function Areas({ g }: { g: any }) {
  return (
    <div className="br-areas">
      <div className="br-area"><span>วิหาร</span><b>{g.sanctuary ? 'กุหลาบขาว' : '-'}</b></div>
      <div className="br-area"><span>แท่นบูชา</span><b>{g.sacrifice}/{g.save}</b></div>
      <div className="br-area"><span>ความตาย</span><b>{g.death}/{g.kill}</b></div>
    </div>
  )
}

function Seats({ g }: { g: any }) {
  return (
    <div className="bg-chips">
      {g.ids.map((id: string) => (
        <Chip key={id} id={id} tone={g.turn === id && g.phase === 'play' ? 'ink' : g.coin === id ? 'gold' : undefined}>
          <small>มือ {g.counts[id]}{g.crystals[id] ? ' · คริสตัล' : ''}{id in g.played ? (g.played[id] ? ' · ลง' : ' · ไม่ลง') : ''}{g.forced[id] === 'must' ? ' · ต้องลง' : g.forced[id] === 'cannot' ? ' · ห้ามลง' : ''}</small>
        </Chip>
      ))}
    </div>
  )
}

function Reveal({ g }: { g: any }) {
  const name = useName()
  return (
    <div className="br-hand">
      {g.reveal.length ? g.reveal.map((r: any, i: number) => <span key={i} className={'br-card ' + cls(r.c)}>{CN[r.c as C]}{r.by && <small>{name(r.by)}</small>}</span>) : <p className="muted">ไม่มีใครลงการ์ด</p>}
    </div>
  )
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const { players } = useUi()
  return (
    <div className="bg-stage center">
      <Areas g={g} />
      <Seats g={g} />
      {g.phase === 'give' && <p className="h2">{name(g.coin)} ยกเหรียญให้คนที่จะใช้คริสตัล</p>}
      {g.spell && g.phase !== 'give' && <p className="h3">คริสตัล {g.spell} · {g.spellText}</p>}
      {g.phase === 'spell' && <p>{name(g.user)} กำลังเลือกเป้าหมายของเวท</p>}
      {g.phase === 'play' && <p className="h2">ตาของ {name(g.turn)}: ลงการ์ดหรือไม่ลง</p>}
      {(g.phase === 'spell10' || g.phase === 'swap10') && <p>{g.phase === 'spell10' ? name(g.user) + ' เลือกว่าจะสลับการ์ดของใคร' : name(g.swapT) + ' เลือกการ์ดที่จะสลับ'}</p>}
      {(g.phase === 'result' || g.phase === 'end') && <>
        <Reveal g={g} />
        {g.winner ? <h1 className="h1">{g.winner === 'rose' ? 'ฝ่ายกุหลาบชนะ' : 'ฝ่ายดาบชนะ'} · {g.why}</h1> : null}
        {g.phase === 'result' && <button className="btn btn-pri" onClick={() => host({ t: 'next' })}>{g.winner ? 'ดูบททั้งหมด' : 'รอบถัดไป'}</button>}
      </>}
      {g.roles && <div className="ww-cards">{players.map(p => <div key={p.id} className={'ww-card' + (BLADE.includes(g.roles[p.id]) ? ' dead' : ' win')}><b>{p.name}</b><span>{CN[g.roles[p.id] as C]}</span></div>)}</div>}
      <Log lines={g.log} />
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  const [two, setTwo] = useState<string[]>([])
  const others = players.map(p => p.id).filter(id => id !== myId)
  const myTurn = g.phase === 'play' && g.turn === myId
  const handAct = myTurn || (g.phase === 'swap10' && g.swapT === myId)
  // plain spans inside the hold card: the hold itself is a button and buttons cannot nest
  const hand = (
    <span className="br-hand">
      {me.hand.map((c: C, i: number) => handAct
        ? <button key={i} type="button" className={'br-card ' + cls(c)} onClick={() => act(g.phase === 'swap10' ? { t: 'swapPick', i } : { t: 'play', i })}>{CN[c]}</button>
        : <span key={i} className={'br-card ' + cls(c)}>{CN[c]}</span>)}
    </span>
  )
  return (
    <div className="bg-stack">
      <Hold label="กดค้างเพื่อดูบทและคริสตัล">
        <span className="ww-role"><b>{CN[me.role as C]}</b><small>ฝ่าย{me.side === 'rose' ? 'กุหลาบ' : 'ดาบ'}{me.crystal ? ` · คริสตัล ${me.crystal}: ${SPELL[me.crystal]}` : ' · ใช้คริสตัลแล้ว'}</small></span>
        {me.info.slice(-4).map((x: string, i: number) => <p key={i} className="small">{x}</p>)}
      </Hold>
      <Section title={`การ์ดในมือ (${me.hand.length})`}>
        {/* the hand holds your secret role: show it openly only while you have to pick a card, otherwise press and hold */}
        {handAct ? hand : <Hold label="กดค้างเพื่อดูการ์ดในมือ">{hand}{me.played && <p className="small muted">รอบนี้คุณลง {CN[me.played as C]}</p>}</Hold>}
        {myTurn && <button className="btn btn-sec" disabled={g.forced[myId] === 'must'} onClick={() => act({ t: 'play', i: null })}>ไม่ลงการ์ด</button>}
        {myTurn && <p className="small">ถึงตาคุณ แตะการ์ดเพื่อลงคว่ำ{g.forced[myId] === 'must' ? ' (รอบนี้ต้องลง)' : ''}</p>}
        {g.phase === 'swap10' && g.swapT === myId && <p className="small">เวทสลับการ์ด: แตะการ์ดในมือที่จะสลับกับใบที่ลงไป</p>}
      </Section>
      {g.phase === 'give' && g.coin === myId && (
        <Section title="ยกเหรียญให้คนที่จะใช้คริสตัล">
          <PickPlayer ids={others.filter(id => g.crystals[id]).length ? others.filter(id => g.crystals[id]) : [myId]} onPick={id => act({ t: 'give', id })} />
        </Section>
      )}
      {g.phase === 'spell' && g.user === myId && (
        <Section title={`ใช้เวทคริสตัล ${g.spell}`}>
          <p className="small">{g.spellText}</p>
          {g.spell === 5 ? <>
            <PickPlayer ids={players.map(p => p.id).filter(id => g.counts[id] > 0)} picked={two} onPick={id => setTwo(x => x.includes(id) ? x.filter(y => y !== id) : [...x, id].slice(-2))} />
            <button className="btn btn-pri" disabled={two.length !== 2} onClick={() => { act({ t: 'spell', ids: two }); setTwo([]) }}>ผูกคู่</button>
          </> : <PickPlayer ids={others.filter(id => g.spell === 7 || g.counts[id] > 0)} onPick={id => act({ t: 'spell', id })} />}
        </Section>
      )}
      {g.phase === 'spell10' && g.user === myId && (
        <Section title="เวทสลับการ์ด (เลือกไม่ใช้ได้)">
          <PickPlayer ids={others.filter(id => g.played[id] && g.counts[id] > 0)} onPick={id => act({ t: 'swap', id })} />
          <button className="btn btn-ghost" onClick={() => act({ t: 'swap', id: null })}>ไม่ใช้</button>
        </Section>
      )}
      {(g.phase === 'result' || g.phase === 'end') && (
        <Section title={g.winner ? (g.winner === 'rose' ? 'ฝ่ายกุหลาบชนะ' : 'ฝ่ายดาบชนะ') : 'ผลรอบนี้'}>
          <Reveal g={g} />
          {g.phase === 'result' && g.coin === myId && <button className="btn btn-pri" onClick={() => act({ t: 'next' })}>{g.winner ? 'จบเกม' : 'รอบถัดไป'}</button>}
        </Section>
      )}
      {g.phase === 'play' && !myTurn && <p className="muted">ตาของ {name(g.turn)}</p>}
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, look: true,
  narrate: (g, name) =>
    g.phase === 'give' ? 'รอบที่ ' + g.round + ' ' + name(g.coin) + ' ยกเหรียญให้คนที่จะใช้คริสตัล'
    : g.phase === 'spell' ? name(g.user) + ' ใช้เวทคริสตัล ' + g.spellText
    : g.phase === 'spell10' ? name(g.user) + ' เลือกว่าจะใช้เวทสลับการ์ดหรือไม่'
    : g.phase === 'swap10' ? name(g.swapT) + ' เลือกการ์ดในมือที่จะสลับ'
    : g.phase === 'play' ? 'ตาของ ' + name(g.turn) + ' ลงการ์ดคว่ำ หรือไม่ลง'
    : g.phase === 'result' ? (g.winner ? (g.winner === 'rose' ? 'ฝ่ายกุหลาบชนะ ' : 'ฝ่ายดาบชนะ ') + g.why : 'เปิดผลรอบนี้ ดูที่จอกลาง')
    : g.phase === 'end' ? 'จบเกม ' + (g.winner === 'rose' ? 'ฝ่ายกุหลาบชนะ' : 'ฝ่ายดาบชนะ') : '',
  howto: [
    'ทุกคนมีการ์ด 3 ใบ (ผี ผู้ศรัทธา และบทลับ) และคริสตัลเวท 1 อัน',
    'ทุกรอบ คนถือเหรียญยกให้คนที่จะใช้คริสตัล แล้ววนกันลงการ์ดคว่ำหรือไม่ลง',
    'สับแล้วเปิด มีฝ่ายดาบ = ดอกตูมตาย ไม่มี = ดอกตูมถึงแท่นบูชา กุหลาบขาวเจอดาบ ฝ่ายดาบชนะทันที',
    'คริสตัลหมดแล้วฝ่ายกุหลาบยังถือการ์ดฝ่ายตัวเอง ฝ่ายดาบชนะ',
  ],
}
export default mod
