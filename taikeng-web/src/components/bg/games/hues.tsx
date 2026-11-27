'use client'
// ทายสี (Hues and Cues): describe one colour of a 30x16 grid with a 1-word then a 2-word cue.
// Cues are spoken out loud; only the cue giver uses a phone (to pick the colour). Pins go on the shared screen.
import { useEffect, useState } from 'react'
import { HOST, nameOf, type GameLogic } from '@/lib/bg/types'
import { Icon } from '../../Icon'
import { Banner, Chip, Log, LookUp, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

const ROWS = 16, COLS = 30
const ROW_L = 'ABCDEFGHIJKLMNOP'
export const PIN_COLORS = ['#E0474C', '#3FA7D6', '#F2C14E', '#6FBF73', '#9B6BD3', '#F28F3B', '#1B998B', '#F78CA2', '#5C6B73', '#121310']

export function hueColor(r: number, c: number) {
  const h = Math.round((c / COLS) * 360)
  const l = Math.round(86 - r * (72 / (ROWS - 1)))
  const s = r < 2 ? 55 : r > 13 ? 45 : 72
  return `hsl(${h} ${s}% ${l}%)`
}
const coord = (r: number, c: number) => ROW_L[r] + (c + 1)
const dist = (a: [number, number], b: [number, number]) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]))

type Pin = { pid: string; r: number; c: number; n: 1 | 2 }
type S = {
  order: string[]
  turn: number
  total: number
  phase: 'pick' | 'cue1' | 'guess1' | 'cue2' | 'guess2' | 'score' | 'end'
  choices: [number, number][]
  target: [number, number] | null
  cue1: string; cue2: string | null
  pins: Pin[]
  queue: string[]
  scores: Record<string, number>
  lastGave: Record<string, number>
  gained: Record<string, number>
  log: string[]
}
const giver = (s: S) => s.order[s.turn % s.order.length]

function newTurn(s: S, rnd: () => number) {
  s.phase = 'pick'
  const set = new Set<string>()
  s.choices = []
  while (s.choices.length < 4) {
    const rc: [number, number] = [Math.floor(rnd() * ROWS), Math.floor(rnd() * COLS)]
    if (!set.has(rc.join())) { set.add(rc.join()); s.choices.push(rc) }
  }
  s.target = null; s.cue1 = ''; s.cue2 = null; s.pins = []; s.queue = []; s.gained = {}
}

function score(s: S) {
  const t = s.target!
  const g = giver(s)
  const gained: Record<string, number> = {}
  for (const p of s.pins) {
    const d = dist(t, [p.r, p.c])
    const pts = d === 0 ? 3 : d === 1 ? 2 : d === 2 ? 1 : 0
    gained[p.pid] = (gained[p.pid] ?? 0) + pts
    if (d <= 1) gained[g] = (gained[g] ?? 0) + 1
  }
  for (const [k, v] of Object.entries(gained)) s.scores[k] = (s.scores[k] ?? 0) + v
  s.gained = gained
  s.lastGave[g] = s.turn
  s.phase = 'score'
}

const logic: GameLogic<S> = {
  id: 'hues', title: 'ปริศนาเฉดสีสวรรค์', icon: 'palette', min: 3, max: 10,
  blurb: 'คนใบ้เลือกสีลับ 1 สีจากตาราง แล้วใบ้ด้วยคำ ใครวางหมุดใกล้สีนั้นที่สุดได้คะแนนมาก',
  setup(players, _o, _d, ctx) {
    const order = players.map(p => p.id)
    const s: S = {
      order, turn: 0, total: order.length * (order.length <= 6 ? 2 : 1), phase: 'pick', choices: [], target: null, cue1: '', cue2: null,
      pins: [], queue: [], scores: Object.fromEntries(order.map(id => [id, 0])), lastGave: {}, gained: {}, log: [],
    }
    s.turn = Math.floor(ctx.rnd() * order.length)
    s.total += s.turn
    newTurn(s, ctx.rnd)
    return s
  },
  act(s, by, a, ctx) {
    const g = giver(s)
    if (a.t === 'next' && (by === HOST || by === g) && s.phase === 'score') {
      s.turn++
      if (s.turn >= s.total) { s.phase = 'end'; return }
      newTurn(s, ctx.rnd); return
    }
    const n = s.order.indexOf(g)
    const all = s.order.length
    if (a.t === 'pick' && by === g && s.phase === 'pick') {
      const rc = s.choices[a.i]; if (!rc) return 'เลือกสีไม่ถูกต้อง'
      s.target = rc; s.phase = 'cue1'
      return
    }
    if (a.t === 'cue1' && (by === g || by === HOST) && s.phase === 'cue1') {
      s.log.push(`${nameOf(ctx, g)} ใบ้รอบแรกเสร็จสิ้น`)
      s.phase = 'guess1'
      s.queue = Array.from({ length: all - 1 }, (_, k) => s.order[(n + 1 + k) % all])
      return
    }
    if (a.t === 'cue2' && (by === g || by === HOST) && s.phase === 'cue2') {
      s.log.push(`${nameOf(ctx, g)} ใบ้รอบสองเสร็จสิ้น`)
      s.phase = 'guess2'
      s.queue = Array.from({ length: all - 1 }, (_, k) => s.order[(n - 1 - k + all * 2) % all])
      return
    }
    // the player whose turn it is taps on their phone; the shared screen can place for players without a phone
    if (a.t === 'pin' && (by === s.queue[0] || by === HOST) && (s.phase === 'guess1' || s.phase === 'guess2')) {
      const pid = s.queue[0]
      const r = Number(a.r), c = Number(a.c)
      if (!(r >= 0 && r < ROWS && c >= 0 && c < COLS)) return 'ช่องไม่ถูกต้อง'
      if (s.pins.some(p => p.r === r && p.c === c)) return 'ช่องนี้มีหมุดแล้ว'
      s.pins.push({ pid, r, c, n: s.phase === 'guess1' ? 1 : 2 })
      s.log.push(`${nameOf(ctx, pid)} วางหมุดที่ ${coord(r, c)}`)
      s.queue.shift()
      if (!s.queue.length) {
        if (s.phase === 'guess1') s.phase = 'cue2'
        else score(s)
      }
      return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s) {
    const show = s.phase === 'score' || s.phase === 'end'
    let ranking: string[] = []
    if (s.phase === 'end') ranking = [...s.order].sort((a, b) => (s.scores[b] - s.scores[a]) || ((s.lastGave[b] ?? -1) - (s.lastGave[a] ?? -1)))
    return {
      order: s.order, giver: giver(s), phase: s.phase, cue1: s.cue1, cue2: s.cue2, pins: s.pins, queue: s.queue,
      target: show ? s.target : null, scores: s.scores, gained: s.gained, round: s.turn - (s.total - s.order.length * (s.order.length <= 6 ? 2 : 1)) + 1,
      rounds: s.order.length * (s.order.length <= 6 ? 2 : 1), ranking, log: s.log,
    }
  },
  priv: (s, pid) => (pid === giver(s) ? { choices: s.phase === 'pick' ? s.choices : null, target: s.target } : {}),
}

function Board({ pins, target, order, onTap, pending, small }: { pins: Pin[]; target?: [number, number] | null; order: string[]; onTap?: (r: number, c: number) => void; pending?: [number, number] | null; small?: boolean }) {
  const at = new Map(pins.map(p => [p.r + ',' + p.c, p]))
  return (
    <div className={'hc-board' + (small ? ' small' : '')}>
      <div className="hc-grid" style={{ gridTemplateColumns: `minmax(16px, 20px) repeat(${COLS}, minmax(0, 1fr))` }}>
        <span />
        {Array.from({ length: COLS }, (_, c) => <span key={c} className="hc-lab">{c + 1}</span>)}
        {Array.from({ length: ROWS }, (_, r) => [
          <span key={'l' + r} className="hc-lab">{ROW_L[r]}</span>,
          ...Array.from({ length: COLS }, (_, c) => {
            const p = at.get(r + ',' + c)
            const inF = target && dist(target, [r, c]) <= 1
            const isT = target && target[0] === r && target[1] === c
            const pend = pending && pending[0] === r && pending[1] === c
            return (
              <button key={r + '-' + c} type="button" className={'hc-cell' + (inF ? ' frame' : '') + (isT ? ' tgt' : '') + (pend ? ' pend' : '')}
                style={{ background: hueColor(r, c) }} disabled={!onTap || !!p} onClick={() => onTap?.(r, c)} aria-label={coord(r, c)}>
                {p && <span className="hc-pin" style={{ background: PIN_COLORS[order.indexOf(p.pid) % PIN_COLORS.length] }}>{p.n}</span>}
              </button>
            )
          }),
        ])}
      </div>
    </div>
  )
}

function Scores({ g }: { g: any }) {
  return (
    <div className="bg-chips">
      {g.order.map((id: string, i: number) => (
        <Chip key={id} id={id} tone={g.giver === id ? 'ink' : undefined}>
          <i className="hc-dot" style={{ background: PIN_COLORS[i % PIN_COLORS.length] }} />
          <b className="mono">{g.scores[id]}</b>{g.gained[id] ? <span className="mono ok">+{g.gained[id]}</span> : null}
        </Chip>
      ))}
    </div>
  )
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const [pend, setPend] = useState<[number, number] | null>(null)
  const who = g.queue[0]
  useEffect(() => setPend(null), [who, g.phase])
  if (g.phase === 'end') {
    return (
      <div className="bg-stage center">
        <Banner tone="gold" kicker="จบเกม" title={name(g.ranking[0]) + ' ชนะ'} sub="คะแนนเท่ากัน คนที่เป็นคนใบ้ล่าสุดชนะ" />
        <ol className="bg-rank">{g.ranking.map((id: string) => <li key={id}><span className="grow">{name(id)}</span><b className="mono">{g.scores[id]}</b></li>)}</ol>
      </div>
    )
  }
  const placing = g.phase === 'guess1' || g.phase === 'guess2'
  const tap = (r: number, c: number) => {
    if (pend && pend[0] === r && pend[1] === c) { setPend(null); host({ t: 'pin', r, c }); return }
    setPend([r, c])
  }
  const giver = name(g.giver)
  let banner
  if (g.phase === 'pick') {
    banner = <Banner tone="ink" kicker={`รอบ ${g.round}/${g.rounds}`} title={<>คนใบ้: {giver}</>} sub={<>{giver} เลือกสีลับบนมือถือ คนอื่นห้ามแอบดู</>} />
  } else if (g.phase === 'cue1') {
    banner = (
      <Banner tone="ink" kicker={`รอบ ${g.round}/${g.rounds} · คำใบ้รอบแรก`} title={<>{giver} ใบ้ 1 คำ</>} sub="คนใบ้บอกคำใบ้ 1 คำด้วยปากเปล่า แล้วกดเสร็จสิ้น"
        right={<button className="btn btn-lg bg-banner-btn" onClick={() => host({ t: 'cue1' })}><Icon name="check" size={18} />เสร็จสิ้น</button>} />
    )
  } else if (placing) {
    banner = (
      <Banner tone="accent" kicker={g.phase === 'guess1' ? `${giver} ใบ้รอบแรกแล้ว` : `${giver} ใบ้รอบสองแล้ว`}
        title={<>ตา {name(who)} วางหมุด{g.phase === 'guess2' ? 'ที่สอง' : ''}</>}
        sub={!who?.startsWith('l') ? <>จิ้มสีบนมือถือของ {name(who)}</> : pend ? <>เลือก {coord(pend[0], pend[1])} แตะช่องเดิมอีกครั้งเพื่อวาง</> : 'ไม่มีมือถือ: แตะช่องสีบนจอนี้ 1 ครั้งเพื่อเลือก แตะซ้ำเพื่อวาง'}
        right={<span className="hc-pinbig" style={{ background: PIN_COLORS[g.order.indexOf(who) % PIN_COLORS.length] }} />} />
    )
  } else if (g.phase === 'cue2') {
    banner = (
      <Banner tone="ink" kicker="หมุดรอบแรกครบแล้ว · คำใบ้รอบที่ 2" title={<>{giver} ใบ้เพิ่มไม่เกิน 2 คำ</>} sub="คนใบ้บอกคำใบ้รอบสองด้วยปากเปล่า แล้วกดเสร็จสิ้น"
        right={<button className="btn btn-lg bg-banner-btn" onClick={() => host({ t: 'cue2' })}><Icon name="check" size={18} />เสร็จสิ้น</button>} />
    )
  } else {
    banner = (
      <Banner tone="ok" kicker="เฉลย" title={<>สีของ {giver} คือ <span className="mono">{g.target && coord(g.target[0], g.target[1])}</span></>} sub="ตรงเป๊ะได้ 3 · ในกรอบ 3×3 ได้ 2 · ติดกรอบได้ 1"
        right={<button className="btn btn-lg bg-banner-btn" onClick={() => host({ t: 'next' })}><Icon name="next" size={18} />รอบถัดไป</button>} />
    )
  }
  return (
    <div className="bg-stage">
      {banner}
      <Board pins={g.pins} target={g.target} order={g.order} pending={pend} onTap={placing && who?.startsWith('l') ? tap : undefined} />
      <Scores g={g} />
      <Log lines={g.log} />
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId } = useUi()
  const name = useName()
  const isG = g.giver === myId
  if (g.phase === 'end') return <Section title={'จบเกม · ' + name(g.ranking[0]) + ' ชนะ'}><Scores g={g} /></Section>
  if (isG && g.phase === 'pick' && me.choices) {
    return (
      <div className="bg-stack">
        <Banner tone="ink" title="คุณเป็นคนใบ้" sub="เลือก 1 สี ห้ามให้ใครเห็น" />
        <div className="hc-choices">
          {me.choices.map(([r, c]: [number, number], i: number) => (
            <button key={i} className="hc-choice" style={{ background: hueColor(r, c) }} onClick={() => act({ t: 'pick', i })}><span>{coord(r, c)}</span></button>
          ))}
        </div>
      </div>
    )
  }
  if (isG && me.target) {
    const cueRound = g.phase === 'cue1' ? 1 : g.phase === 'cue2' ? 2 : 0
    return (
      <div className="bg-stack">
        <Banner tone="ink" title="สีลับของคุณ" sub="ใบ้ด้วยปากเปล่า ห้ามชื่อสีพื้นฐาน พิกัด หรือของในห้อง" />
        <div className="hc-secret" style={{ background: hueColor(me.target[0], me.target[1]) }}><b className="mono">{coord(me.target[0], me.target[1])}</b></div>
        {cueRound ? (
          <>
            <p className="center"><b>{cueRound === 1 ? 'รอบแรก: ใบ้ 1 คำ' : 'รอบสอง: ใบ้เพิ่มไม่เกิน 2 คำ'}</b></p>
            <button className="btn btn-pri btn-lg" onClick={() => act({ t: cueRound === 1 ? 'cue1' : 'cue2' })}><Icon name="check" size={18} />เสร็จสิ้น</button>
          </>
        ) : (
          <p className="muted center">{g.phase === 'guess1' ? 'ทุกคนกำลังวางหมุดแรก' : g.phase === 'guess2' ? 'ทุกคนกำลังวางหมุดที่สอง' : 'ดูเฉลยบนจอกลาง'}</p>
        )}
      </div>
    )
  }
  const myTurn = (g.phase === 'guess1' || g.phase === 'guess2') && g.queue[0] === myId
  if (myTurn) return <PinPhone g={g} act={act} />
  return (
    <LookUp text={g.phase === 'pick' ? <>{name(g.giver)} กำลังเลือกสี</> : g.phase === 'cue1' ? <>ฟังคำใบ้รอบแรกจาก <b>{name(g.giver)}</b></> : g.phase === 'cue2' ? <>ฟังคำใบ้รอบสองจาก <b>{name(g.giver)}</b></> : (g.phase === 'guess1' || g.phase === 'guess2') ? <>ตา <b>{name(g.queue[0])}</b> วางหมุด</> : 'ฟังคำใบ้ ถึงตาคุณแล้วจิ้มสีบนมือถือนี้'}>
      <Scores g={g} />
    </LookUp>
  )
}

/** your turn: tap a colour on your own phone, then confirm */
function PinPhone({ g, act }: { g: any; act: PhoneProps['act'] }) {
  const [pend, setPend] = useState<[number, number] | null>(null)
  return (
    <div className="bg-stack">
      <Banner tone="accent" kicker={g.phase === 'guess1' ? 'หมุดแรก' : 'หมุดที่สอง'} title="ตาคุณวางหมุด" sub="จิ้มช่องสีที่ตรงกับคำใบ้ แล้วกดยืนยัน" />
      <Board pins={g.pins} order={g.order} small pending={pend} onTap={(r, c) => setPend([r, c])} />
      {pend && <div className="hc-mine"><span style={{ background: hueColor(pend[0], pend[1]) }} />เลือก <b className="mono">{coord(pend[0], pend[1])}</b></div>}
      <button className="btn btn-pri btn-lg" disabled={!pend} onClick={() => { act({ t: 'pin', r: pend![0], c: pend![1] }); setPend(null) }}><Icon name="check" size={18} />วางหมุด {pend && coord(pend[0], pend[1])}</button>
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone,
  howto: [
    'คนใบ้เลือกสีลับบนมือถือ แล้วใบ้รอบแรก 1 คำ กด "เสร็จสิ้น" ให้ทุกคนผลัดกันวางหมุดแรก',
    'จากนั้นคนใบ้ต้องใบ้รอบสองเพิ่มไม่เกิน 2 คำ แล้วกด "เสร็จสิ้น" เพื่อวางหมุดที่สองย้อนลำดับ',
    'ตรงสี 3 / ในกรอบ 3×3 ได้ 2 / ติดกรอบได้ 1 คนใบ้ได้ 1 ต่อหมุดในกรอบ',
    'ห้ามใช้ชื่อสีพื้นฐาน พิกัด หรือของในห้อง',
  ],
}
export default mod
