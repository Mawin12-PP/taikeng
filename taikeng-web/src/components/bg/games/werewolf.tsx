'use client'
// หมาป่าหลายคืน (Werewolves of Miller's Hollow): nights and days until one side is gone.
import { useState } from 'react'
import { HOST, nameOf, pickOne, shuffled, topVoted, type Ctx, type GameLogic } from '@/lib/bg/types'
import { Chip, Countdown, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type Role = 'wolf' | 'villager' | 'seer' | 'witch' | 'hunter' | 'cupid' | 'girl' | 'thief'
const RN: Record<Role, string> = { wolf: 'Werewolf', villager: 'Villager', seer: 'Seer', witch: 'Witch', hunter: 'Hunter', cupid: 'Cupid', girl: 'Little Girl', thief: 'Thief' }
const RD: Record<Role, string> = {
  wolf: 'ทุกคืนเลือกเหยื่อร่วมกับหมาป่าตัวอื่น', villager: 'ไม่มีพลังพิเศษ ช่วยหาหมาป่า', seer: 'ทุกคืนดูบทของคน 1 คน',
  witch: 'มียาชุบชีวิต 1 ขวด ยาพิษ 1 ขวด ใช้ได้อย่างละครั้ง ใช้กับตัวเองได้', hunter: 'ตายแล้วยิงคนอื่นตายตามได้ 1 คน',
  cupid: 'คืนแรกจับคู่คนรัก 2 คน คนหนึ่งตาย อีกคนตายตาม', girl: 'ตอนหมาป่าตื่น แอบดูได้ว่าหมาป่ากำลังเล็งใคร (ในแอปไม่เห็นตัวหมาป่า)',
  thief: 'คืนแรกดูการ์ดเหลือ 2 ใบ เลือกสลับได้ ถ้าเป็นหมาป่าทั้งคู่ต้องสลับ',
}
type Step = 'thief' | 'cupid' | 'lovers' | 'seer' | 'wolves' | 'witch'
const STEP_TEXT: Record<Step, string> = {
  thief: 'หัวขโมย ตื่น ดูการ์ดที่เหลือ แล้วเลือกสลับ', cupid: 'คิวปิด ตื่น เลือกคนรักสองคน', lovers: 'คนรัก ตื่น ดูว่าคู่ของคุณคือใคร',
  seer: 'ผู้หยั่งรู้ ตื่น เลือกดูบทของคนหนึ่งคน', wolves: 'มนุษย์หมาป่า ตื่น เลือกเหยื่อ', witch: 'แม่มด ตื่น จะใช้ยาไหม',
}
type Phase = 'night' | 'dawn' | 'hunter' | 'succ' | 'elect' | 'day' | 'vote' | 'end'
type S = {
  ids: string[]
  role: Record<string, Role>
  alive: Record<string, boolean>
  extra: Role[]
  lovers: string[]
  sheriff: string | null
  night: number
  steps: Step[]
  step: number
  phase: Phase
  until: number
  secs: number
  talk: number
  done: Record<string, boolean>
  wolfVote: Record<string, string>
  victim: string | null
  heal: boolean
  poison: string | null
  potions: { heal: boolean; poison: boolean }
  peek: string[]
  info: Record<string, string[]>
  votes: Record<string, string>
  hunters: string[]
  succFrom: string | null
  after: 'day' | 'night' | 'elect'
  news: string[]
  winner: '' | 'village' | 'wolves' | 'lovers'
  log: string[]
}
const living = (s: S) => s.ids.filter(id => s.alive[id])
const has = (s: S, r: Role) => s.ids.filter(id => s.role[id] === r)

function stepsFor(s: S): Step[] {
  const inGame = new Set<Role>(Object.values(s.role))
  const first: Step[] = s.night === 1 ? [...(inGame.has('thief') || s.extra.length ? (['thief'] as Step[]) : []), ...(inGame.has('cupid') ? (['cupid', 'lovers'] as Step[]) : [])] : []
  return [...first, ...(inGame.has('seer') ? (['seer'] as Step[]) : []), 'wolves', ...(inGame.has('witch') ? (['witch'] as Step[]) : [])]
}
const stepActors = (s: S, st: Step): string[] => {
  if (st === 'lovers') return s.lovers.filter(id => s.alive[id])
  const r: Role = st === 'wolves' ? 'wolf' : (st as Role)
  return living(s).filter(id => s.role[id] === r)
}

function enterStep(s: S, ctx: Ctx) {
  const st = s.steps[s.step]
  s.done = {}
  s.until = ctx.now + s.secs * 1000 * (st === 'wolves' ? 2 : 1)
  if (st === 'lovers') for (const id of stepActors(s, st)) (s.info[id] ??= []).push('คู่รักของคุณคือ ' + nameOf(ctx, s.lovers.find(x => x !== id)!))
  if (st === 'witch') {
    lockVictim(s, ctx)
    for (const id of stepActors(s, st)) (s.info[id] ??= []).push(`คืนที่ ${s.night}: เหยื่อของหมาป่าคือ ${s.victim ? nameOf(ctx, s.victim) : 'ไม่มี'}`)
  }
}
function lockVictim(s: S, ctx: Ctx) {
  if (s.victim !== null) return
  const { top } = topVoted(s.wolfVote)
  s.victim = top.length ? pickOne(top, ctx.rnd) : null
}

function startNight(s: S, ctx: Ctx) {
  s.night++
  s.phase = 'night'
  s.steps = stepsFor(s)
  s.step = 0
  s.wolfVote = {}; s.victim = null; s.heal = false; s.poison = null; s.peek = []; s.votes = {}
  enterStep(s, ctx)
}

function kill(s: S, id: string, ctx: Ctx, why: string) {
  if (!s.alive[id]) return
  s.alive[id] = false
  s.news.push(`${nameOf(ctx, id)} ตาย (${why}) เป็น ${RN[s.role[id]]}`)
  if (s.role[id] === 'hunter') s.hunters.push(id)
  if (s.lovers.includes(id)) { const o = s.lovers.find(x => x !== id)!; if (s.alive[o]) kill(s, o, ctx, 'ตรอมใจตามคนรัก') }
}

function checkWin(s: S): boolean {
  const al = living(s)
  if (s.lovers.length === 2 && al.length === 2 && al.every(id => s.lovers.includes(id)) && (s.role[s.lovers[0]] === 'wolf') !== (s.role[s.lovers[1]] === 'wolf')) { s.winner = 'lovers'; s.phase = 'end'; return true }
  const wolves = al.filter(id => s.role[id] === 'wolf').length
  if (!wolves) { s.winner = 'village'; s.phase = 'end'; return true }
  if (wolves === al.length) { s.winner = 'wolves'; s.phase = 'end'; return true }
  return false
}

/** after deaths: hunters shoot, a dead sheriff names a successor, then continue */
function settle(s: S, ctx: Ctx) {
  if (s.hunters.length) { s.phase = 'hunter'; s.until = ctx.now + 45e3; return }
  if (s.sheriff && !s.alive[s.sheriff]) { s.succFrom = s.sheriff; s.sheriff = null; s.phase = 'succ'; s.until = ctx.now + 45e3; return }
  if (checkWin(s)) { s.until = 0; return }
  if (s.after === 'night') return startNight(s, ctx)
  if (s.after === 'elect' && !s.sheriff) { s.phase = 'elect'; s.votes = {}; s.until = 0; return }
  s.phase = 'day'; s.until = ctx.now + s.talk * 60e3
}

function dawn(s: S, ctx: Ctx) {
  lockVictim(s, ctx)
  s.news = [`เช้าวันที่ ${s.night}`]
  const deaths: [string, string][] = []
  if (s.victim && !s.heal) deaths.push([s.victim, 'ถูกหมาป่ากัด'])
  if (s.poison) deaths.push([s.poison, 'ถูกวางยา'])
  if (!deaths.length) s.news.push('เมื่อคืนไม่มีใครตาย')
  for (const [id, why] of deaths) kill(s, id, ctx, why)
  s.log.push(...s.news)
  s.after = s.night === 1 ? 'elect' : 'day'
  s.phase = 'dawn'
  s.until = ctx.now + 8000
}

function closeVote(s: S, ctx: Ctx) {
  const { top } = topVoted(s.votes, v => (v === s.sheriff ? 2 : 1))
  s.news = []
  if (top.length !== 1) { s.news.push('โหวตเสมอ ไม่มีใครถูกแขวนคอ'); s.log.push(...s.news) }
  else { kill(s, top[0], ctx, 'ถูกแขวนคอ'); s.log.push(...s.news) }
  s.votes = {}
  s.after = 'night'
  s.phase = 'dawn'
  s.until = ctx.now + 8000
}

const logic: GameLogic<S> = {
  id: 'werewolf', title: 'อาถรรพ์หมู่บ้านหมาป่าโลหิต', icon: 'paw', min: 4, max: 10,
  blurb: 'กลางคืนหมาป่าเลือกเหยื่อ กลางวันชาวบ้านโหวตแขวนคอคนที่สงสัย เล่นวนจนฝ่ายใดฝ่ายหนึ่งหมด จอกลางเป็นผู้ดำเนินเกม',
  options: [
    // small groups (4-7) start lighter: fewer wolves and fewer special roles, so one night does not decide the game
    { key: 'wolves', label: 'จำนวนหมาป่า', type: 'num', def: n => (n <= 6 ? 1 : 2), min: 1, max: 3, hint: '4-6 คน = 1 · 7-10 คน = 2' },
    { key: 'seer', label: RN.seer, type: 'bool', def: true },
    { key: 'witch', label: RN.witch, type: 'bool', def: n => n >= 5 },
    { key: 'hunter', label: RN.hunter, type: 'bool', def: n => n >= 7 },
    { key: 'cupid', label: RN.cupid, type: 'bool', def: n => n >= 8, hint: 'คู่รักในวงเล็กจบเกมเร็วเกินไป แนะนำ 8 คนขึ้นไป' },
    { key: 'girl', label: RN.girl, type: 'bool', def: false },
    { key: 'thief', label: RN.thief, type: 'bool', def: false, hint: 'เพิ่มชาวบ้าน 2 ใบ' },
    { key: 'secs', label: 'วินาทีต่อบทตอนกลางคืน', type: 'num', def: 20, min: 10, max: 60 },
    { key: 'talk', label: 'เวลาคุยกลางวัน (นาที)', type: 'num', def: 4, min: 1, max: 10 },
  ],
  check(n, o) {
    const sp = (o.wolves ?? 2) + ['seer', 'witch', 'hunter', 'cupid', 'girl', 'thief'].filter(k => o[k]).length
    if (sp > n) return 'บทพิเศษมากกว่าจำนวนผู้เล่น'
    return (o.wolves ?? 2) * 2 >= n ? 'หมาป่าต้องน้อยกว่าครึ่งของผู้เล่น' : null
  },
  setup(players, o, _d, ctx) {
    const ids = players.map(p => p.id)
    const deck: Role[] = [...Array(o.wolves ?? 2).fill('wolf'), ...(['seer', 'witch', 'hunter', 'cupid', 'girl', 'thief'] as Role[]).filter(r => o[r])]
    while (deck.length < ids.length + (o.thief ? 2 : 0)) deck.push('villager')
    const sh = shuffled(deck, ctx.rnd)
    const s: S = {
      ids, role: Object.fromEntries(ids.map((id, i) => [id, sh[i]])), alive: Object.fromEntries(ids.map(id => [id, true])),
      extra: sh.slice(ids.length), lovers: [], sheriff: null, night: 0, steps: [], step: 0, phase: 'night', until: 0,
      secs: o.secs ?? 20, talk: o.talk ?? 4, done: {}, wolfVote: {}, victim: null, heal: false, poison: null,
      potions: { heal: true, poison: true }, peek: [], info: {}, votes: {}, hunters: [], succFrom: null, after: 'day', news: [], winner: '', log: [],
    }
    startNight(s, ctx)
    return s
  },
  tick(s, ctx) {
    if (!s.until || ctx.now < s.until) return false
    if (s.phase === 'night') {
      const st = s.steps[s.step]
      if (st === 'thief') { const t = stepActors(s, st)[0]; if (t && !s.done[t] && s.extra.every(r => r === 'wolf')) { swapThief(s, t, 0) } }
      s.step++
      if (s.step >= s.steps.length) dawn(s, ctx)
      else enterStep(s, ctx)
      return true
    }
    if (s.phase === 'dawn') { settle(s, ctx); return true }
    if (s.phase === 'hunter') { s.hunters.shift(); settle(s, ctx); return true }
    if (s.phase === 'succ') { s.sheriff = pickOne(living(s), ctx.rnd); s.log.push(`สุ่มนายอำเภอใหม่: ${nameOf(ctx, s.sheriff)}`); settle(s, ctx); return true }
    if (s.phase === 'day') { s.phase = 'vote'; s.until = 0; s.votes = {}; return true }
    return false
  },
  act(s, by, a, ctx) {
    if (s.phase === 'end') return 'เกมจบแล้ว'
    if (by === HOST) {
      if (a.t === 'skip' && s.phase === 'day') { s.phase = 'vote'; s.until = 0; s.votes = {}; return }
      if (a.t === 'close' && s.phase === 'vote') { closeVote(s, ctx); return }
      if (a.t === 'close' && s.phase === 'elect') { electClose(s, ctx); return }
      return 'จอกลางทำอย่างนี้ไม่ได้ตอนนี้'
    }
    // the hunter and the sheriff act right after they die, so these two come before the alive check
    if (s.phase === 'hunter') {
      if (s.hunters[0] !== by) return 'ไม่ใช่ตาคุณ'
      if (!s.alive[a.id] || a.id === by) return 'เลือกคนที่ยังมีชีวิต'
      s.hunters.shift(); s.news = []; kill(s, a.id, ctx, 'ถูกนายพรานยิง'); s.log.push(...s.news); settle(s, ctx); return
    }
    if (s.phase === 'succ') {
      if (s.succFrom !== by) return 'ไม่ใช่ตาคุณ'
      if (!s.alive[a.id]) return 'เลือกคนที่ยังมีชีวิต'
      s.sheriff = a.id; s.log.push(`นายอำเภอใหม่: ${nameOf(ctx, a.id)}`); s.succFrom = null; settle(s, ctx); return
    }
    if (!s.alive[by]) return 'คุณตายแล้ว ดูอย่างเดียว'
    if (s.phase === 'elect' || s.phase === 'vote') {
      if (!s.alive[a.id]) return 'เลือกคนที่ยังมีชีวิต'
      if (s.phase === 'vote' && s.lovers.includes(by) && s.lovers.includes(a.id)) return 'คนรักโหวตแขวนคอคู่ของตัวเองไม่ได้'
      s.votes[by] = a.id
      if (living(s).every(id => id in s.votes)) (s.phase === 'vote' ? closeVote : electClose)(s, ctx)
      return
    }
    if (s.phase !== 'night') return 'ไม่ใช่ช่วงที่ต้องกด'
    const st = s.steps[s.step]
    if (st === 'wolves' && a.t === 'peek' && s.role[by] === 'girl') {
      const { top } = topVoted(s.wolfVote)
      s.peek = top
      ;(s.info[by] ??= []).push(`คืนที่ ${s.night}: หมาป่ากำลังเล็ง ${top.map(x => nameOf(ctx, x)).join(', ') || 'ยังไม่มีใคร'}`)
      return
    }
    if (!stepActors(s, st).includes(by)) return 'ยังไม่ถึงตาคุณ'
    const add = (t: string) => (s.info[by] ??= []).push(t)
    if (st === 'thief') {
      if (s.done[by]) return 'ทำไปแล้ว'
      const k = a.k as number | null
      if (k == null && s.extra.every(r => r === 'wolf')) return 'การ์ดเป็นหมาป่าทั้งคู่ ต้องสลับ'
      if (k != null) swapThief(s, by, k)
      add(k == null ? 'คุณไม่สลับการ์ด' : 'คุณสลับเป็น' + RN[s.role[by]]); s.done[by] = true; return
    }
    if (st === 'cupid') {
      const ids: string[] = a.ids ?? []
      if (ids.length !== 2 || ids[0] === ids[1] || !ids.every(id => s.ids.includes(id))) return 'เลือก 2 คน'
      s.lovers = ids; add('คุณจับคู่ ' + ids.map(id => nameOf(ctx, id)).join(' กับ ')); s.done[by] = true; return
    }
    if (st === 'seer') {
      if (s.done[by]) return 'ดูไปแล้วคืนนี้'
      if (!s.alive[a.id] || a.id === by) return 'เลือกคนอื่นที่ยังมีชีวิต'
      add(`คืนที่ ${s.night}: ${nameOf(ctx, a.id)} คือ${RN[s.role[a.id]]}`); s.done[by] = true; return
    }
    if (st === 'wolves') {
      if (!s.alive[a.id] || s.role[a.id] === 'wolf') return 'เลือกเหยื่อที่ไม่ใช่หมาป่า'
      s.wolfVote[by] = a.id; return
    }
    if (st === 'witch') {
      if (s.done[by]) return 'ตัดสินใจไปแล้ว'
      if (a.heal) { if (!s.potions.heal || !s.victim) return 'ใช้ยาชุบชีวิตไม่ได้'; s.heal = true; s.potions.heal = false }
      if (a.poison) { if (!s.potions.poison || !s.alive[a.poison]) return 'ใช้ยาพิษไม่ได้'; s.poison = a.poison; s.potions.poison = false }
      add(`คืนที่ ${s.night}: ${a.heal ? 'ใช้ยาชุบชีวิต ' : ''}${a.poison ? 'วางยา ' + nameOf(ctx, a.poison) : ''}${!a.heal && !a.poison ? 'ไม่ใช้ยา' : ''}`)
      s.done[by] = true; return
    }
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s) {
    const st = s.phase === 'night' ? s.steps[s.step] : null
    const end = s.phase === 'end'
    return {
      phase: s.phase, night: s.night, step: st, stepText: st ? STEP_TEXT[st] : '', stepNo: s.step, until: s.until,
      alive: s.alive, sheriff: s.sheriff, news: s.news, hunter: s.hunters[0] ?? null, succFrom: s.succFrom,
      voted: Object.keys(s.votes), winner: s.winner, log: s.log, after: s.after,
      roles: end ? s.role : Object.fromEntries(s.ids.filter(id => !s.alive[id]).map(id => [id, s.role[id]])),
      lovers: end ? s.lovers : [],
    }
  },
  priv(s, pid) {
    const st = s.phase === 'night' ? s.steps[s.step] : null
    const r = s.role[pid]
    const turn = st && s.alive[pid] && stepActors(s, st).includes(pid) && !s.done[pid] ? st : null
    return {
      role: r, info: s.info[pid] ?? [], turn, alive: s.alive[pid], lover: s.lovers.includes(pid) ? s.lovers.find(x => x !== pid) : null,
      extra: turn === 'thief' ? s.extra : null, wolves: r === 'wolf' ? has(s, 'wolf') : null, wolfVote: r === 'wolf' ? s.wolfVote : null,
      victim: turn === 'witch' ? s.victim : null, potions: r === 'witch' ? s.potions : null, canPeek: r === 'girl' && st === 'wolves' && s.alive[pid],
    }
  },
}

function swapThief(s: S, id: string, k: number) {
  const old = s.role[id]
  s.role[id] = s.extra[k]
  s.extra[k] = old
}
function electClose(s: S, ctx: Ctx) {
  const { top } = topVoted(s.votes)
  s.sheriff = top.length ? pickOne(top, ctx.rnd) : pickOne(living(s), ctx.rnd)
  s.log.push(`นายอำเภอ: ${nameOf(ctx, s.sheriff)}`)
  s.votes = {}
  s.phase = 'day'; s.until = ctx.now + s.talk * 60e3
}

const WIN: Record<string, string> = { village: 'ชาวบ้านชนะ', wolves: 'หมาป่าชนะ', lovers: 'คู่รักชนะ' }

function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const { players } = useUi()
  const al = players.filter(p => g.alive[p.id])
  return (
    <div className="bg-stage center ww-night">
      <div className="bg-chips">
        {players.map(p => (
          <Chip key={p.id} id={p.id} tone={g.alive[p.id] ? (g.sheriff === p.id ? 'gold' : undefined) : 'bad'}>
            {g.sheriff === p.id && <small>นายอำเภอ</small>}{!g.alive[p.id] && <small>{RN[g.roles[p.id] as Role]}</small>}
          </Chip>
        ))}
      </div>
      {g.phase === 'night' && <><p className="muted">คืนที่ {g.night} · ทุกคนหลับตา</p><h1 className="h1">{g.stepText}</h1><Countdown until={g.until} big /></>}
      {g.phase === 'dawn' && <><h1 className="h1">{g.after === 'night' ? 'ผลโหวต' : 'เช้าแล้ว'}</h1>{g.news.map((x: string, i: number) => <p key={i} className="h3">{x}</p>)}</>}
      {g.phase === 'hunter' && <><h1 className="h1">{name(g.hunter)} เป็นนายพราน</h1><p>กำลังเลือกคนที่จะยิง</p><Countdown until={g.until} /></>}
      {g.phase === 'succ' && <><h1 className="h1">นายอำเภอตาย</h1><p>{name(g.succFrom)} กำลังเลือกผู้สืบทอด</p><Countdown until={g.until} /></>}
      {g.phase === 'elect' && <><h1 className="h1">เลือกตั้งนายอำเภอ</h1><p>โหวตบนมือถือ {g.voted.length}/{al.length}</p><button className="btn btn-ghost" onClick={() => host({ t: 'close' })}>ปิดโหวต</button></>}
      {g.phase === 'day' && <><h1 className="h1">กลางวัน คุยหาหมาป่า</h1><Countdown until={g.until} big /><button className="btn btn-sec" onClick={() => host({ t: 'skip' })}>โหวตเลย</button></>}
      {g.phase === 'vote' && <><h1 className="h1">โหวตแขวนคอ</h1><p>นายอำเภอได้ 2 เสียง · เสมอไม่มีใครตาย · โหวตแล้ว {g.voted.length}/{al.length}</p><button className="btn btn-ghost" onClick={() => host({ t: 'close' })}>ปิดโหวต</button></>}
      {g.phase === 'end' && <><h1 className="h1">{WIN[g.winner]}</h1>
        <div className="ww-cards">{players.map(p => <div key={p.id} className={'ww-card' + (g.alive[p.id] ? '' : ' dead')}><b>{p.name}</b><span>{RN[g.roles[p.id] as Role]}</span>{g.lovers.includes(p.id) && <small>คนรัก</small>}</div>)}</div></>}
      <Log lines={g.log} />
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  const [pk, setPk] = useState<string[]>([])
  const [poison, setPoison] = useState<string | null>(null)
  const [heal, setHeal] = useState(false)
  const alive = players.filter(p => g.alive[p.id]).map(p => p.id)
  const others = alive.filter(id => id !== myId)
  return (
    <div className="bg-stack">
      <Hold label="กดค้างเพื่อดูบทของคุณ">
        <span className="ww-role"><b>{RN[me.role as Role]}</b><small>{RD[me.role as Role]}</small></span>
        {me.wolves && <p className="small">หมาป่า: {me.wolves.map(name).join(', ')}</p>}
        {me.lover && <p className="small">คนรัก: {name(me.lover)}</p>}
        {me.info.slice(-4).map((x: string, i: number) => <p key={i} className="small">{x}</p>)}
      </Hold>
      {!me.alive && g.phase !== 'end' && <p className="note warn">คุณตายแล้ว ดูต่อได้ แต่ห้ามบอกใบ้</p>}
      {g.phase === 'night' && me.alive && (
        <Section title={me.turn ? 'ถึงตาคุณ' : 'กลางคืน หลับตาไว้'}>
          {!me.turn && !me.canPeek && <p className="muted">รอจนจบกลางคืน</p>}
          {me.canPeek && <button className="btn btn-sec" onClick={() => act({ t: 'peek' })}>แอบดูว่าหมาป่าเล็งใคร</button>}
          {me.turn === 'thief' && <>
            <p>การ์ดที่เหลือ: {me.extra.map((r: Role) => RN[r]).join(', ')}</p>
            <div className="bg-row wrap">{me.extra.map((r: Role, k: number) => <button key={k} className="btn btn-sec grow" onClick={() => act({ k })}>สลับเป็น {RN[r]}</button>)}
              <button className="btn btn-ghost" onClick={() => act({ k: null })}>ไม่สลับ</button></div>
          </>}
          {me.turn === 'cupid' && <>
            <PickPlayer ids={alive} picked={pk} onPick={id => setPk(x => x.includes(id) ? x.filter(y => y !== id) : [...x, id].slice(-2))} />
            <button className="btn btn-pri" disabled={pk.length !== 2} onClick={() => { act({ ids: pk }); setPk([]) }}>จับคู่</button>
          </>}
          {me.turn === 'lovers' && <p>คู่รักของคุณคือ <b>{name(me.lover)}</b></p>}
          {me.turn === 'seer' && <><p>เลือกดูบทของ 1 คน</p><PickPlayer ids={others} onPick={id => act({ id })} /></>}
          {me.turn === 'wolves' && <>
            <p>เลือกเหยื่อ (หมาป่าทุกตัวควรเลือกคนเดียวกัน)</p>
            <PickPlayer ids={others.filter(id => !me.wolves?.includes(id))} picked={me.wolfVote?.[myId]} onPick={id => act({ id })}
              note={id => { const n = Object.values(me.wolfVote ?? {}).filter(v => v === id).length; return n ? <small> ({n})</small> : null }} />
          </>}
          {me.turn === 'witch' && <>
            <p>เหยื่อคืนนี้: <b>{me.victim ? name(me.victim) : 'ไม่มี'}</b></p>
            {me.potions.heal && me.victim && <label className="bg-opt"><input type="checkbox" checked={heal} onChange={e => setHeal(e.target.checked)} /> ใช้ยาชุบชีวิต</label>}
            {me.potions.poison && <><p className="small">ยาพิษ (ไม่ใช้ก็ได้)</p><PickPlayer ids={alive} picked={poison} onPick={id => setPoison(p => (p === id ? null : id))} /></>}
            <button className="btn btn-pri" onClick={() => act({ heal, poison })}>ยืนยัน</button>
          </>}
        </Section>
      )}
      {g.phase === 'hunter' && g.hunter === myId && <Section title="คุณเป็นนายพราน ยิงใคร"><PickPlayer ids={others} onPick={id => act({ id })} /></Section>}
      {g.phase === 'succ' && g.succFrom === myId && <Section title="เลือกนายอำเภอคนต่อไป"><PickPlayer ids={others} onPick={id => act({ id })} /></Section>}
      {(g.phase === 'elect' || g.phase === 'vote') && me.alive && (
        <Section title={g.phase === 'elect' ? 'เลือกนายอำเภอ' : 'โหวตแขวนคอ'}>
          {g.voted.includes(myId) ? <p className="muted">โหวตแล้ว เปลี่ยนใจได้จนกว่าจะปิดโหวต</p> : null}
          <PickPlayer ids={g.phase === 'elect' ? alive : others.filter(id => !(g.phase === 'vote' && id === me.lover))} onPick={id => act({ id })} />
        </Section>
      )}
      {g.phase === 'day' && <Section title={<>กลางวัน <Countdown until={g.until} /></>}><p className="muted">คุยกันหาหมาป่า</p></Section>}
      {g.phase === 'dawn' && <Section title="ข่าว">{g.news.map((x: string, i: number) => <p key={i}>{x}</p>)}</Section>}
      {g.phase === 'end' && <Section title={WIN[g.winner]}><p className="muted">ดูบทของทุกคนบนจอกลาง</p></Section>}
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, look: true,
  narrate: (g, name) =>
    g.phase === 'night' ? (g.stepNo === 0 ? 'คืนที่ ' + g.night + ' ราตรีมาเยือน ทุกคนหลับตา ' : '') + g.stepText
    : g.phase === 'dawn' ? 'เช้าแล้ว ทุกคนลืมตา ' + g.news.join(' ')
    : g.phase === 'day' ? 'คุยกันหาหมาป่า'
    : g.phase === 'elect' ? 'เลือกนายอำเภอ ทุกคนโหวตบนมือถือ'
    : g.phase === 'vote' ? 'โหวตแขวนคอ บนมือถือ'
    : g.phase === 'hunter' ? name(g.hunter) + ' นายพรานตายแล้ว เลือกคนที่จะยิงตามไปด้วย'
    : g.phase === 'succ' ? 'นายอำเภอ ' + name(g.succFrom) + ' ตาย เลือกนายอำเภอคนต่อไป'
    : g.phase === 'end' ? 'จบเกม ' + (WIN[g.winner] ?? '') : '',
  howto: [
    'ทุกคนได้บทลับ กลางคืนจอกลางเรียกทีละบท คนที่ถึงตาทำบนมือถือ',
    'หมาป่าเลือกเหยื่อร่วมกัน แม่มดชุบชีวิตหรือวางยาได้อย่างละครั้ง',
    'วันแรกเลือกนายอำเภอ (โหวตได้ 2 เสียง) กลางวันโหวตแขวนคอ เสมอไม่มีใครตาย',
    'หมาป่าหมด ชาวบ้านชนะ · ชาวบ้านหมด หมาป่าชนะ',
  ],
}
export default mod
