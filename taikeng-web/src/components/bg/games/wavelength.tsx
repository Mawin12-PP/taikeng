'use client'
// คลื่นความคิด (Wavelength): played on the shared screen only. The screen acts as game leader:
// it calls each step out loud with a short countdown; players end each step themselves.
import { useEffect, useRef, useState } from 'react'
import { HOST, shuffled, type Ctx, type GameLogic } from '@/lib/bg/types'
import { SPECTRUMS } from '@/lib/bg/spectrums'
import { speak } from '@/lib/audio'
import { Icon } from '../../Icon'
import { Banner, Chip, Hold, Log, LookUp, useName, useNow, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type TK = 'A' | 'B'
type Phase = 'ready' | 'peek' | 'go' | 'dial' | 'lrcd' | 'lr' | 'reveal' | 'end'
type S = {
  mode: 'team' | 'coop'
  teams: Record<TK, string[]>
  score: Record<TK, number>
  coop: number
  coopLeft: number
  turn: TK
  turnNo: number
  psyIdx: Record<TK, number>
  coopIdx: number
  psychic: string
  card: [string, string]
  target: number
  dial: number
  phase: Phase
  until: number
  lr: 'L' | 'R' | null
  result: { pts: number; lrOk: boolean | null } | null
  deck: number[]
  deckPos: number
  sudden: number
  log: string[]
}
const TN: Record<TK, string> = { A: 'ทีมแดง', B: 'ทีมน้ำเงิน' }
const oth = (t: TK): TK => (t === 'A' ? 'B' : 'A')
const W = 7 // width of one scoring zone in degrees
const CD_READY = 5000
const CD_SHORT = 3000

function pointsFor(v: number, t: number) {
  const d = Math.abs(v - t)
  return d <= W / 2 ? 4 : d <= W * 1.5 ? 3 : d <= W * 2.5 ? 2 : 0
}

const RATING: [number, string][] = [[25, 'สุดยอดอัจฉริยะ'], [22, 'สมองเทพ'], [19, 'คลื่นตรงกันเป๊ะ'], [16, 'ชนะ'], [13, 'เกือบแล้ว'], [10, 'ไม่เลว'], [7, 'ลองเป่าดูอีกที'], [4, 'ลองปิดเปิดใหม่'], [0, 'เสียบปลั๊กหรือยัง']]
const rating = (n: number) => RATING.find(([m]) => n >= m)![1]

function newTurn(s: S, ctx: Ctx) {
  if (s.mode === 'team') {
    const t = s.teams[s.turn]
    s.psychic = t[s.psyIdx[s.turn] % t.length]
    s.psyIdx[s.turn]++
  } else {
    const all = [...s.teams.A, ...s.teams.B]
    s.psychic = all[s.coopIdx % all.length]
    s.coopIdx++
  }
  s.turnNo++
  s.card = SPECTRUMS[s.deck[s.deckPos++ % s.deck.length]]
  s.target = W * 2.5 + ctx.rnd() * (180 - W * 5)
  s.dial = 90
  s.lr = null
  s.result = null
  s.phase = 'ready'
  s.until = ctx.now + CD_READY
}

function reveal(s: S) {
  s.phase = 'reveal'
  s.until = 0
  const pts = pointsFor(s.dial, s.target)
  if (s.mode === 'coop') {
    const p = pts === 4 ? 3 : pts
    s.coop += p
    if (pts === 4) { s.coopLeft++; s.log.push('เข้าเป้ากลาง ได้การ์ดเพิ่ม 1 ใบ') }
    s.result = { pts: p, lrOk: null }
    return
  }
  s.score[s.turn] += pts
  let lrOk: boolean | null = null
  if (s.lr) {
    lrOk = s.lr === 'L' ? s.target < s.dial : s.target > s.dial
    if (lrOk && pts !== 4) s.score[oth(s.turn)] += 1
  }
  s.result = { pts, lrOk }
  s.log.push(`${TN[s.turn]} ได้ ${pts}` + (lrOk ? ` · ${TN[oth(s.turn)]} ทายซ้ายขวาถูก +${pts === 4 ? 0 : 1}` : ''))
}

/** leave a countdown step */
function afterCountdown(s: S, ctx: Ctx) {
  s.until = 0
  if (s.phase === 'ready') s.phase = 'peek'
  else if (s.phase === 'go') s.phase = 'dial'
  else if (s.phase === 'lrcd') s.phase = 'lr'
  else return false
  void ctx
  return true
}

const logic: GameLogic<S> = {
  id: 'wavelength', title: 'ดัชนีสื่อจิตพิชิตใจ', icon: 'compass', min: 2, max: 10,
  blurb: 'เล่นบนจอกลางจอเดียว คนใบ้แอบดูเป้าบนหน้าปัดระหว่างคำคู่ตรงข้าม แล้วใบ้ 1 อย่างให้ทีมหมุนเข็มให้ใกล้ที่สุด',
  options: [
    { key: 'mode', label: 'โหมด', type: 'pick', def: 'auto', choices: [{ v: 'auto', label: 'อัตโนมัติ (4 คนขึ้นไปแข่งทีม)' }, { v: 'team', label: 'แข่ง 2 ทีม' }, { v: 'coop', label: 'ร่วมมือทีมเดียว' }] },
    { key: 'voice', label: 'ผู้นำเกมพูดบอกแต่ละขั้น', type: 'bool', def: true },
  ],
  check: (n, o) => (o.mode === 'team' && n < 4 ? 'โหมดแข่งทีมต้องมีอย่างน้อย 4 คน' : null),
  setup(players, o, _d, ctx) {
    const ids = shuffled(players.map(p => p.id), ctx.rnd)
    const mode: S['mode'] = o.mode === 'auto' ? (ids.length >= 4 ? 'team' : 'coop') : o.mode
    const teams = mode === 'team' ? { A: ids.filter((_, i) => i % 2 === 0), B: ids.filter((_, i) => i % 2 === 1) } : { A: ids, B: [] }
    const s: S & { voice: boolean } = {
      mode, teams, score: { A: 0, B: 1 }, coop: 0, coopLeft: 7, turn: 'A', turnNo: 0, psyIdx: { A: 0, B: 0 }, coopIdx: 0,
      psychic: '', card: ['', ''], target: 90, dial: 90, phase: 'ready', until: 0, lr: null, result: null,
      deck: shuffled(SPECTRUMS.map((_, i) => i), ctx.rnd), deckPos: 0, sudden: 0, log: [], voice: o.voice !== false,
    }
    newTurn(s, ctx)
    return s
  },
  tick(s, ctx) {
    if (!s.until || ctx.now < s.until) return false
    return afterCountdown(s, ctx)
  },
  act(s, by, a, ctx) {
    // phones: the guessing team turns the dial and locks it; everything else happens on the shared screen
    if (by !== HOST) {
      if (s.phase !== 'dial' || (a.t !== 'dial' && a.t !== 'lock')) return 'ทำบนจอกลาง'
      if (by === s.psychic) return 'คนใบ้ห้ามช่วยหมุน'
      const onTeam = s.mode === 'coop' || s.teams[s.turn].includes(by)
      if (!onTeam) return 'ไม่ใช่ตาทีมคุณ'
    }
    if (a.t === 'skip' && s.until) { afterCountdown(s, ctx); return }
    if (a.t === 'peeked' && s.phase === 'peek') { s.phase = 'go'; s.until = ctx.now + CD_SHORT; return }
    if (a.t === 'dial' && s.phase === 'dial') { s.dial = Math.max(0, Math.min(180, Number(a.v) || 0)); return }
    if (a.t === 'lock' && s.phase === 'dial') {
      if (s.mode === 'team') { s.phase = 'lrcd'; s.until = ctx.now + CD_SHORT } else reveal(s)
      return
    }
    if (a.t === 'lr' && s.phase === 'lr') { s.lr = a.v === 'L' ? 'L' : 'R'; reveal(s); return }
    if (a.t === 'next' && s.phase === 'reveal') {
      if (s.mode === 'coop') {
        s.coopLeft--
        if (s.coopLeft <= 0) { s.phase = 'end'; return }
        newTurn(s, ctx); return
      }
      const pts = s.result?.pts ?? 0
      const { A, B } = s.score
      if (s.sudden > 0) {
        s.sudden--
        if (s.sudden === 0) { if (A !== B) { s.phase = 'end'; return } s.sudden = 2 }
      } else if (Math.max(A, B) >= 10) {
        if (A !== B) { s.phase = 'end'; return }
        s.sudden = 2
        s.log.push('คะแนนเสมอ เล่นต่อทีมละ 1 ตา')
      }
      const catchUp = !s.sudden && pts === 4 && s.score[s.turn] < s.score[oth(s.turn)]
      if (catchUp) s.log.push(`${TN[s.turn]} ได้ 4 แต่ยังตามอยู่ เล่นต่ออีกตา`)
      else s.turn = oth(s.turn)
      newTurn(s, ctx); return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s) {
    const show = s.phase === 'reveal' || s.phase === 'end'
    return {
      mode: s.mode, teams: s.teams, score: s.score, coop: s.coop, coopLeft: s.coopLeft, turn: s.turn, turnNo: s.turnNo, psychic: s.psychic,
      card: s.card, dial: s.dial, phase: s.phase, until: s.until, lr: s.lr, result: s.result,
      target: show ? s.target : null, peek: s.phase === 'peek' ? s.target : null,
      sudden: s.sudden, log: s.log, rating: s.mode === 'coop' ? rating(s.coop) : null, voice: (s as any).voice !== false,
      winner: s.phase === 'end' && s.mode === 'team' ? (s.score.A > s.score.B ? 'A' : 'B') : null,
    }
  },
  priv: () => ({}),
}

/* ---------- dial drawing ---------- */
const pt = (deg: number, r: number) => {
  const a = Math.PI - (deg / 180) * Math.PI
  return [100 + r * Math.cos(a), 100 - r * Math.sin(a)]
}
function wedge(a0: number, a1: number, r = 92) {
  const [x0, y0] = pt(Math.max(0, a0), r)
  const [x1, y1] = pt(Math.min(180, a1), r)
  return `M100 100 L${x0} ${y0} A${r} ${r} 0 0 1 ${x1} ${y1} Z`
}
function Dial({ card, dial, target, onDrag, hideNeedle }: { card: [string, string]; dial: number; target?: number | null; onDrag?: (v: number) => void; hideNeedle?: boolean }) {
  const ref = useRef<SVGSVGElement>(null)
  const drag = (e: React.PointerEvent) => {
    if (!onDrag || !ref.current) return
    if (e.type === 'pointerdown') (e.target as Element).setPointerCapture?.(e.pointerId)
    if (e.type === 'pointermove' && !e.buttons) return
    const r = ref.current.getBoundingClientRect()
    const x = ((e.clientX - r.left) / r.width) * 200 - 100
    const y = 100 - ((e.clientY - r.top) / r.height) * 110
    const deg = 180 - (Math.atan2(Math.max(0, y), x) * 180) / Math.PI
    onDrag(Math.round(Math.max(0, Math.min(180, deg))))
  }
  const [nx, ny] = pt(dial, 88)
  const zones: [number, number, string, string][] = target == null ? [] : [
    [-2.5, -1.5, '#F2C14E', '2'], [-1.5, -0.5, '#F28F3B', '3'], [-0.5, 0.5, '#E0474C', '4'], [0.5, 1.5, '#F28F3B', '3'], [1.5, 2.5, '#F2C14E', '2'],
  ]
  return (
    <div className="wl-dial">
      <div className="wl-ends"><b className="wl-end l">{card[0]}</b><b className="wl-end r">{card[1]}</b></div>
      <svg ref={ref} viewBox="0 -2 200 112" onPointerDown={drag} onPointerMove={drag} style={{ touchAction: onDrag ? 'none' : undefined, cursor: onDrag ? 'grab' : undefined }}>
        <path d={wedge(0, 180, 96)} fill="#2A2C3E" stroke="#121310" strokeWidth="2" />
        {target != null && zones.map(([a, b, c, l]) => {
          const [lx, ly] = pt(target + ((a + b) / 2) * W, 70)
          return <g key={a}><path d={wedge(target + a * W, target + b * W)} fill={c} /><text x={lx} y={ly} fontSize="7" fontWeight="700" textAnchor="middle" fill="#121310">{l}</text></g>
        })}
        {!hideNeedle && <line x1="100" y1="100" x2={nx} y2={ny} stroke="#FF5A5F" strokeWidth="3.5" strokeLinecap="round" />}
        <circle cx="100" cy="100" r="8" fill="#FF5A5F" stroke="#121310" strokeWidth="2" />
      </svg>
    </div>
  )
}

function Head({ g }: { g: any }) {
  return (
    <div className="wl-head">
      {g.mode === 'team' ? (['A', 'B'] as TK[]).map(t => (
        <div key={t} className={'wl-team ' + (t === 'A' ? 'cn-r' : 'cn-b') + (g.turn === t ? ' on' : '')}>
          <div className="cn-team-h"><b>{TN[t]}</b><b className="wl-score mono">{g.score[t]}</b></div>
          <div className="bg-chips">{g.teams[t].map((id: string) => <Chip key={id} id={id} tone={id === g.psychic ? 'ink' : undefined} />)}</div>
        </div>
      )) : <div className="wl-team on"><div className="cn-team-h"><b>ร่วมมือ</b><b className="wl-score mono">{g.coop}</b></div><span className="muted">การ์ดเหลือ {g.coopLeft}</span></div>}
    </div>
  )
}

/** what the game leader says at each step */
function script(g: any, name: (id: string) => string) {
  const psy = name(g.psychic)
  const team = g.mode === 'team' ? TN[g.turn as TK] : 'ทุกคน'
  const opp = g.mode === 'team' ? TN[oth(g.turn)] : ''
  switch (g.phase as Phase) {
    case 'ready': return { k: g.mode === 'team' ? 'ตาของ' + team : 'ตาที่ ' + g.turnNo, t: <>{psy} เป็นคนใบ้</>, say: `ตาของ${team} ${psy} เป็นคนใบ้ ทุกคนยกเว้น${psy} หลับตา`, sub: <>ทุกคนยกเว้น {psy} หลับตาหรือหันหลังให้จอ</> }
    case 'peek': return { k: 'คนอื่นหลับตาอยู่', t: <>{psy} แอบดูเป้า</>, say: '', sub: 'กดค้างที่หน้าปัดเพื่อดูเป้า จำตำแหน่งแล้วคิดคำใบ้ เสร็จแล้วกดปุ่ม' }
    case 'go': return { k: 'เตรียมลืมตา', t: 'ทุกคนลืมตาได้', say: `ทุกคนลืมตาได้ ${psy} ใบ้ได้เลย`, sub: <>{psy} พูดคำใบ้ 1 อย่าง ห้ามตัวเลข ห้ามคำบนการ์ด</> }
    case 'dial': return { k: <>{psy} ใบ้แล้ว</>, t: <>{team}หมุนเข็ม</>, say: '', sub: <>หมุนเข็มบนมือถือของทีม ตกลงกันแล้วกดล็อก (คนใบ้ห้ามช่วย)</> }
    case 'lrcd': return { k: 'ล็อกเข็มแล้ว', t: <>{opp} เตรียมทาย</>, say: `${opp} ทายว่าเป้าอยู่ซ้ายหรือขวาของเข็ม`, sub: 'เป้าอยู่ซ้ายหรือขวาของเข็ม' }
    case 'lr': return { k: opp, t: 'เป้าอยู่ซ้ายหรือขวา', say: '', sub: 'ทายถูกได้ 1 คะแนน (ถ้าอีกทีมไม่ได้ 4)' }
    case 'reveal': return { k: 'เฉลย', t: <>ได้ {g.result?.pts ?? 0} คะแนน</>, say: `ได้ ${g.result?.pts ?? 0} คะแนน`, sub: g.result?.lrOk != null ? <>{opp} ทาย{g.lr === 'L' ? 'ซ้าย' : 'ขวา'} {g.result.lrOk ? 'ถูก' : 'ผิด'}</> : 'กลางเป้า 4 · ข้าง 3 · นอก 2' }
    default: return { k: '', t: '', say: '', sub: '' }
  }
}

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const now = useNow()
  const [mute, setMute] = useState(!g.voice)
  const sc = script(g, name)
  useEffect(() => {
    if (!mute && sc.say) speak(sc.say, 'th-TH', 0.95)
  }, [g.phase, g.turnNo]) // eslint-disable-line react-hooks/exhaustive-deps

  if (g.phase === 'end') {
    return (
      <div className="bg-stage center">
        {g.mode === 'team'
          ? <Banner tone={g.winner === 'A' ? 'r' : 'b'} kicker="จบเกม" title={`${TN[g.winner as TK]} ชนะ`} sub={`${g.score.A} : ${g.score.B}`} />
          : <Banner tone="gold" kicker="จบเกม" title={`${g.coop} คะแนน`} sub={g.rating} />}
        <Log lines={g.log} />
      </div>
    )
  }
  const tone = g.mode === 'team' ? (g.turn === 'A' ? 'r' : 'b') : 'ink'
  const cd = g.until ? Math.max(0, Math.ceil((g.until - now) / 1000)) : 0
  return (
    <div className="bg-stage">
      <Banner tone={g.phase === 'lrcd' || g.phase === 'lr' ? (tone === 'r' ? 'b' : tone === 'b' ? 'r' : 'ink') : tone} kicker={sc.k} title={sc.t} sub={sc.sub}
        right={<button className="icon-btn bg-banner-ic" aria-label={mute ? 'เปิดเสียงผู้นำเกม' : 'ปิดเสียงผู้นำเกม'} onClick={() => setMute(m => !m)}><Icon name={mute ? 'volume-x' : 'volume'} size={20} /></button>} />
      <Head g={g} />
      {g.until ? (
        <div className="wl-cd">
          <b className="wl-cd-n" key={cd}>{cd || ''}</b>
          <button className="btn btn-ghost" onClick={() => host({ t: 'skip' })}>ข้ามการนับ</button>
        </div>
      ) : g.phase === 'peek' ? (
        <div className="wl-peek">
          <Hold label={'กดค้างเพื่อดูเป้า (เฉพาะ ' + name(g.psychic) + ')'}><Dial card={g.card} dial={90} target={g.peek} hideNeedle /></Hold>
          <button className="btn btn-pri btn-lg" onClick={() => host({ t: 'peeked' })}><Icon name="check" size={18} />จำได้แล้ว คิดคำใบ้เสร็จ</button>
        </div>
      ) : (
        <>
          <Dial card={g.card} dial={g.dial} target={g.target} />
          <div className="bg-row center">
            {g.phase === 'dial' && <button className="btn btn-pri btn-lg" onClick={() => host({ t: 'lock' })}><Icon name="lock" size={18} />ล็อกเข็ม</button>}
            {g.phase === 'lr' && <>
              <button className="btn btn-sec btn-xl" onClick={() => host({ t: 'lr', v: 'L' })}><Icon name="back" size={22} />ซ้าย</button>
              <button className="btn btn-sec btn-xl" onClick={() => host({ t: 'lr', v: 'R' })}>ขวา<Icon name="next" size={22} /></button>
            </>}
            {g.phase === 'reveal' && <button className="btn btn-pri btn-lg" onClick={() => host({ t: 'next' })}><Icon name="next" size={18} />ตาถัดไป</button>}
          </div>
        </>
      )}
      <Log lines={g.log} />
    </div>
  )
}

function Phone({ g, act }: PhoneProps) {
  const name = useName()
  const { myId } = useUi()
  const [v, setV] = useState<number>(g.dial)
  const last = useRef(0)
  const timer = useRef<any>(null)
  useEffect(() => { if (Date.now() - last.current > 600) setV(g.dial) }, [g.dial])
  const isPsy = g.psychic === myId
  const myTeam: TK = g.teams.A.includes(myId) ? 'A' : 'B'
  const onTurn = g.mode === 'coop' || myTeam === g.turn
  const send = (x: number) => {
    setV(x); last.current = Date.now()
    clearTimeout(timer.current)
    timer.current = setTimeout(() => act({ t: 'dial', v: x }), 100)
  }
  const role = g.mode === 'team' ? <div className={'bg-role ' + (myTeam === 'A' ? 'cn-r' : 'cn-b')}><span>คุณอยู่</span><b>{TN[myTeam]}</b></div> : null
  if (g.phase === 'end') { // the phone said "look at the screen, your team's turn" after the game was over
    return (
      <div className="bg-stack">
        {role}
        {g.mode === 'team'
          ? <Banner tone={g.winner === 'A' ? 'r' : 'b'} kicker="จบเกม" title={`${TN[g.winner as TK]} ชนะ`} sub={`${TN.A} ${g.score.A} : ${g.score.B} ${TN.B}`} />
          : <Banner tone="gold" kicker="จบเกม" title={`${g.coop} คะแนน`} sub={g.rating} />}
      </div>
    )
  }
  if (g.phase === 'dial' && onTurn && !isPsy) {
    return (
      <div className="bg-stack">
        {role}
        <Banner tone={g.mode === 'team' ? (myTeam === 'A' ? 'r' : 'b') : 'ink'} title="หมุนเข็ม" sub={<>ฟังคำใบ้จาก {name(g.psychic)} ลากเข็มให้ตรง ตกลงกับทีมแล้วกดล็อก</>} />
        <Dial card={g.card} dial={v} onDrag={send} />
        <input type="range" min={0} max={180} value={v} onChange={e => send(Number(e.target.value))} className="wl-range" aria-label="หมุนเข็ม" />
        <button className="btn btn-pri btn-lg" onClick={() => act({ t: 'lock' })}><Icon name="lock" size={18} />ล็อกเข็ม</button>
      </div>
    )
  }
  const text = g.phase === 'dial'
    ? (isPsy ? 'ทีมกำลังหมุนเข็ม คุณห้ามช่วย' : 'อีกทีมกำลังหมุนเข็ม')
    : <>ทำตามที่จอกลางบอก ตอนนี้คนใบ้คือ <b>{name(g.psychic)}</b> · ถึงตาทีมคุณหมุนเข็ม จะหมุนบนมือถือนี้</>
  return <div className="bg-stack">{role}<LookUp text={text} /></div>
}

const mod: GameMod = {
  logic, Screen, Phone,
  howto: [
    'จอกลางเป็นผู้นำเกม บอกทีละขั้นว่าใครต้องทำอะไร และนับถอยหลังก่อนเริ่มแต่ละขั้น',
    'คนใบ้แอบดูเป้าบนจอตอนคนอื่นหลับตา แล้วพูดคำใบ้ 1 อย่าง (ห้ามตัวเลข ห้ามคำบนการ์ด)',
    'ทีมหมุนเข็มบนมือถือตัวเองแล้วกดล็อก กลางเป้า 4 ข้าง 3 นอก 2 อีกทีมทายซ้าย/ขวาถูกได้ 1',
    'ได้ 4 แต่ยังตามอยู่ เล่นต่ออีกตา ถึง 10 ก่อนชนะ · 2–3 คนเล่นร่วมมือ 7 การ์ด',
  ],
}
export default mod
