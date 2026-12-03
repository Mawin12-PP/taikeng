'use client'
// ทายคำลับ (Codenames): exactly two screens.
// 1) the shared screen: players tap words there.
// 2) one spymaster screen (any device that joins the room) shared by both team leaders: shows the key.
// Clues are spoken out loud; nobody else needs to join.
import { useEffect, useState, type CSSProperties } from 'react'
import { HOST, shuffled, type GameLogic } from '@/lib/bg/types'
import { Icon } from '../../Icon'
import { Banner, Log, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type T = 'r' | 'b'
type K = T | 'n' | 'a'
type S = {
  words: string[]
  key: K[]
  open: boolean[]
  start: T
  turn: T
  turnNo: number
  phase: 'play' | 'end'
  made: number
  last: { i: number; k: K } | null
  winner: T | null
  why: string
  log: string[]
}
const TN: Record<T, string> = { r: 'ทีมแดง', b: 'ทีมน้ำเงิน' }
const KN: Record<K, string> = { r: 'คำทีมแดง', b: 'คำทีมน้ำเงิน', n: 'คนเดินผ่าน', a: 'นักฆ่า' }
const other = (t: T): T => (t === 'r' ? 'b' : 'r')
const left = (s: S, t: T) => s.key.filter((k, i) => k === t && !s.open[i]).length

function endTurn(s: S) {
  s.turn = other(s.turn)
  s.turnNo++
  s.made = 0
}

function reveal(s: S, i: number) {
  s.open[i] = true
  const k = s.key[i]
  s.last = { i, k }
  s.log.push(`${TN[s.turn]} เปิด "${s.words[i]}" = ${KN[k]}`)
  if (k === 'a') { s.phase = 'end'; s.winner = other(s.turn); s.why = TN[s.turn] + ' เปิดเจอนักฆ่า'; return }
  for (const t of ['r', 'b'] as T[]) if (left(s, t) === 0) { s.phase = 'end'; s.winner = t; s.why = TN[t] + ' เปิดคำครบ'; return }
  if (k !== s.turn) return endTurn(s)
  s.made++
}

const USED_KEY = 'taikeng:codenames:used:v1'
type UsedPools = { easy: Set<string>; hard: Set<string> }

function loadUsed(): UsedPools {
  try {
    if (typeof localStorage === 'undefined') return { easy: new Set(), hard: new Set() }
    const raw = JSON.parse(localStorage.getItem(USED_KEY) ?? 'null')
    return {
      easy: new Set(Array.isArray(raw?.easy) ? raw.easy : []),
      hard: new Set(Array.isArray(raw?.hard) ? raw.hard : []),
    }
  } catch {
    return { easy: new Set(), hard: new Set() }
  }
}

function saveUsed(used: UsedPools) {
  try {
    if (typeof localStorage === 'undefined') return
    localStorage.setItem(USED_KEY, JSON.stringify({ easy: [...used.easy], hard: [...used.hard] }))
  } catch {}
}

/** Draw `count` words without repeating until the pool is exhausted, then reset the cycle. */
function drawWords(pool: string[], count: number, used: Set<string>, rnd: () => number): string[] {
  const fresh = pool.filter(w => !used.has(w))
  let picked: string[]
  if (fresh.length >= count) {
    picked = shuffled(fresh, rnd).slice(0, count)
  } else {
    const first = shuffled(fresh, rnd)
    used.clear()
    const firstSet = new Set(first)
    const rest = shuffled(pool.filter(w => !firstSet.has(w)), rnd).slice(0, count - first.length)
    picked = [...first, ...rest]
  }
  for (const w of picked) used.add(w)
  return picked
}

const logic: GameLogic<S> = {
  id: 'codenames', title: 'รหัสลับแห่งยุทธภพ', icon: 'grid', min: 1, max: 10,
  blurb: 'ใช้ 2 จอ: จอกลางให้ผู้เล่นแตะเปิดคำ และจอหัวหน้าทีม 1 เครื่องที่หัวหน้าทั้งสองทีมดูร่วมกัน หัวหน้าใบ้ด้วยปากเปล่า 1 คำ + 1 ตัวเลข',
  check: n => (n > 1 ? `ตอนนี้มีมือถือในห้อง ${n} เครื่อง ทุกเครื่องจะเห็นเฉลย ใช้แค่เครื่องเดียวสำหรับหัวหน้าทีม` : null),
  options: [{ key: 'level', label: 'ระดับคำ', type: 'pick', def: 'mix', choices: [{ v: 'easy', label: 'ง่าย' }, { v: 'mix', label: 'ผสม' }, { v: 'hard', label: 'ยาก' }], hint: 'ง่าย = ของใกล้ตัว · ยาก = คำนามธรรมหรือคำที่ตีความได้หลายทาง' }],
  setup(_players, o, data, ctx) {
    // words from public/party/codenames.json: Thai words, no brands, celebrities or transliterated English
    const easy = data.sets?.easy ?? [], hard = data.sets?.hard ?? []
    const used = loadUsed()
    const picked = o.level === 'easy' ? drawWords(easy, 25, used.easy, ctx.rnd)
      : o.level === 'hard' ? drawWords(hard, 25, used.hard, ctx.rnd)
      : [...drawWords(easy, 10, used.easy, ctx.rnd), ...drawWords(hard, 15, used.hard, ctx.rnd)]
    if (picked.length < 25) throw new Error('คลังคำไม่พอ')
    saveUsed(used)
    const words = shuffled(picked, ctx.rnd)
    const start: T = ctx.rnd() < 0.5 ? 'r' : 'b'
    const key = shuffled<K>([...Array(9).fill(start), ...Array(8).fill(other(start)), ...Array(7).fill('n'), 'a'], ctx.rnd)
    return { words, key, open: Array(25).fill(false), start, turn: start, turnNo: 1, phase: 'play', made: 0, last: null, winner: null, why: '', log: [] }
  },
  act(s, by, a) {
    if (by !== HOST) return 'แตะคำบนจอกลาง'
    if (s.phase === 'end') return 'เกมจบแล้ว'
    if (a.t === 'guess') {
      const i = Number(a.i)
      if (!(i >= 0 && i < 25) || s.open[i]) return 'คำนี้เปิดไปแล้ว'
      reveal(s, i); return
    }
    if (a.t === 'pass') {
      if (s.made === 0) return 'ต้องเปิดอย่างน้อย 1 คำก่อนจบตา'
      s.log.push(`${TN[s.turn]} พอแค่นี้`); endTurn(s); return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub: s => ({
    words: s.words, open: s.open.map((o, i) => (o ? s.key[i] : null)), key: s.phase === 'end' ? s.key : null,
    turn: s.turn, turnNo: s.turnNo, phase: s.phase, made: s.made, last: s.last, start: s.start,
    left: { r: left(s, 'r'), b: left(s, 'b') }, winner: s.winner, why: s.why, log: s.log,
  }),
  // every device in the room is the spymaster screen
  priv: s => ({ key: s.key }),
}

const KC: Record<K, string> = { r: 'cn-r', b: 'cn-b', n: 'cn-n', a: 'cn-a' }
// letters that take width: Thai vowel and tone marks sit above or below and add none
const visLen = (w: string) => w.replace(/[ัิ-ฺ็-๎]/g, '').length

function Grid({ g, keyMap, onTap, sel, big }: { g: any; keyMap?: K[] | null; onTap?: (i: number) => void; sel?: number | null; big?: boolean }) {
  return (
    <div className={'cn-grid' + (big ? ' big' : '')}>
      {g.words.map((w: string, i: number) => {
        const o = g.open[i] as K | null
        const k = keyMap?.[i]
        const cls = 'cn-card' + (o ? ' open ' + KC[o] : k ? ' hint ' + KC[k] : '') + (sel === i ? ' sel' : '') + (g.last?.i === i ? ' last' : '')
        return onTap ? (
          <button key={i} type="button" className={cls} disabled={!!o} onClick={() => onTap(i)}>
            <span style={{ '--len': visLen(w) } as CSSProperties}>{w}</span>{sel === i && <small>แตะอีกครั้งเพื่อเปิด</small>}
          </button>
        ) : <div key={i} className={cls}><span style={{ '--len': visLen(w) } as CSSProperties}>{w}</span></div>
      })}
    </div>
  )
}

function Teams({ g }: { g: any }) {
  return (
    <div className="cn-teams">
      {(['r', 'b'] as T[]).map(t => (
        <div key={t} className={'cn-team ' + KC[t] + (g.turn === t && g.phase !== 'end' ? ' on' : '')}>
          <div className="cn-team-h"><b>{TN[t]}{g.start === t && <small className="muted"> · เริ่มก่อน</small>}</b><span className="cn-left">เหลือ <b className="mono">{g.left[t]}</b> คำ</span></div>
        </div>
      ))}
    </div>
  )
}

function Screen({ g, host }: ScreenProps) {
  const [sel, setSel] = useState<number | null>(null)
  useEffect(() => setSel(null), [g.turnNo, g.phase])
  const t = g.turn as T
  const tap = (i: number) => {
    if (sel !== i) { setSel(i); return }
    setSel(null); host({ t: 'guess', i })
  }
  return (
    <div className="bg-stage">
      {g.phase === 'end' ? (
        <Banner tone={g.winner} kicker="จบเกม" title={TN[g.winner as T] + ' ชนะ'} sub={g.why} />
      ) : (
        <Banner tone={t} kicker={'ตาที่ ' + g.turnNo}
          title={'ตา' + TN[t]}
          sub={g.made === 0
            ? <>หัวหน้า{TN[t]}ดูจอหัวหน้าทีม แล้วใบ้ 1 คำ + ตัวเลข ด้วยปากเปล่า ผู้เล่นแตะคำบนจอนี้</>
            : <>เปิดถูกแล้ว {g.made} คำ ทายต่อได้ หรือกดพอแค่นี้</>}
          right={<button className="btn btn-lg bg-banner-btn" disabled={g.made === 0} onClick={() => host({ t: 'pass' })}><Icon name="skip" size={20} />พอแค่นี้ จบตา</button>}
        />
      )}
      {g.last && g.phase !== 'end' && g.last.k !== t && g.made === 0 && (
        <p className={'cn-flash ' + KC[g.last.k as K]} key={g.log.length}>&ldquo;{g.words[g.last.i]}&rdquo; เป็น {KN[g.last.k as K]} เปลี่ยนตา</p>
      )}
      <Teams g={g} />
      <Grid g={g} keyMap={g.key} big onTap={g.phase === 'end' ? undefined : tap} sel={sel} />
      <p className="small muted center">แตะคำ 1 ครั้งเพื่อเลือก แตะซ้ำเพื่อเปิด</p>
      <Log lines={g.log} />
    </div>
  )
}

/** the spymaster screen, shared by both team leaders */
function Phone({ g, me }: PhoneProps) {
  return (
    <div className="bg-stack">
      {g.phase === 'end'
        ? <Banner tone={g.winner} kicker="จบเกม" title={TN[g.winner as T] + ' ชนะ'} sub={g.why} />
        : <Banner tone={g.turn} kicker="จอหัวหน้าทีม" title={'ตา' + TN[g.turn as T]} sub={g.made === 0 ? `หัวหน้า${TN[g.turn as T]} ใบ้ 1 คำ + ตัวเลข ด้วยปากเปล่า` : `เปิดถูกแล้ว ${g.made} คำ ห้ามใบ้เพิ่ม`} />}
      <Teams g={g} />
      <Grid g={g} keyMap={me.key} />
      <div className="cn-legend">
        <span><i className="cn-r" />ทีมแดง</span><span><i className="cn-b" />ทีมน้ำเงิน</span><span><i className="cn-n" />คนเดินผ่าน</span><span><i className="cn-a" />นักฆ่า</span>
      </div>
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, wordsFile: '/party/codenames.json', anyJoin: true,
  joinNote: 'ให้หัวหน้าทีมสแกน QR ด้วยมือถือหรือแท็บเล็ต 1 เครื่อง แล้ววางไว้ให้หัวหน้าทั้งสองทีมดูร่วมกัน ผู้เล่นคนอื่นไม่ต้องเข้าห้อง',
  howto: [
    'แบ่ง 2 ทีมกันเองในวง แต่ละทีมเลือกหัวหน้า 1 คน หัวหน้าสองคนนั่งดูจอหัวหน้าทีมเครื่องเดียวกัน',
    'หัวหน้าใบ้ด้วยปากเปล่า 1 คำ + ตัวเลข ผู้เล่นช่วยกันแตะคำบนจอกลาง (แตะ 1 ครั้งเลือก แตะซ้ำเปิด)',
    'เปิดเจอคำทีมอื่นหรือคนเดินผ่าน จบตา เจอนักฆ่า แพ้ทันที กดพอแค่นี้เพื่อจบตาเอง',
    'ทีมแรกที่เปิดคำของตัวเองครบ ชนะ',
  ],
}
export default mod
