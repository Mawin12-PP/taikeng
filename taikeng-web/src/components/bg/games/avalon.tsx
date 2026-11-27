'use client'
// ภารกิจอัศวิน (The Resistance: Avalon): pick teams, vote, and quietly sabotage quests.
import { useState } from 'react'
import { HOST, nameOf, shuffled, type Ctx, type GameLogic } from '@/lib/bg/types'
import { Chip, Hold, Log, PickPlayer, Section, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

type Role = 'merlin' | 'percival' | 'loyal' | 'assassin' | 'morgana' | 'mordred' | 'oberon' | 'minion'
const RN: Record<Role, string> = { merlin: 'Merlin', percival: 'Percival', loyal: 'Loyal Knight', assassin: 'Assassin', morgana: 'Morgana', mordred: 'Mordred', oberon: 'Oberon', minion: 'Minion of Mordred' }
const RD: Record<Role, string> = {
  merlin: 'รู้ว่าใครเป็นฝ่ายร้าย (ยกเว้นมอร์เดรด) อย่าให้มือสังหารรู้ว่าเป็นคุณ', percival: 'เห็นเมอร์ลินกับมอร์กานา แต่แยกไม่ออก',
  loyal: 'ฝ่ายดี ช่วยให้ภารกิจสำเร็จ', assassin: 'ฝ่ายร้าย จบเกมได้ชี้ตัวเมอร์ลิน', morgana: 'ฝ่ายร้าย ปลอมเป็นเมอร์ลินในสายตาเพอร์ซิวัล',
  mordred: 'ฝ่ายร้าย เมอร์ลินมองไม่เห็น', oberon: 'ฝ่ายร้าย ไม่รู้จักพวกเดียวกัน และพวกเดียวกันไม่รู้จักคุณ', minion: 'ฝ่ายร้าย ทำให้ภารกิจล้ม',
}
const EVIL: Role[] = ['assassin', 'morgana', 'mordred', 'oberon', 'minion']
const isEvil = (r: Role) => EVIL.includes(r)
const EVIL_N: Record<number, number> = { 5: 2, 6: 2, 7: 3, 8: 3, 9: 3, 10: 4 }
const SIZES: Record<number, number[]> = { 5: [2, 3, 2, 3, 3], 6: [2, 3, 4, 3, 4], 7: [2, 3, 3, 4, 4], 8: [3, 4, 4, 5, 5], 9: [3, 4, 4, 5, 5], 10: [3, 4, 4, 5, 5] }
const needFails = (n: number, q: number) => (q === 3 && n >= 7 ? 2 : 1)

type S = {
  ids: string[]
  role: Record<string, Role>
  leader: number
  phase: 'propose' | 'vote' | 'quest' | 'lady' | 'assassin' | 'end'
  team: string[]
  votes: Record<string, boolean>
  last: { team: string[]; votes: Record<string, boolean>; ok: boolean } | null
  rejects: number
  results: { ok: boolean; fails: number }[]
  cards: Record<string, boolean>
  lady: string | null
  ladyUsed: string[]
  seen: Record<string, string[]>
  winner: '' | 'good' | 'evil'
  why: string
  shot: string | null
  log: string[]
}
const n = (s: S) => s.ids.length
const sizeNow = (s: S) => SIZES[n(s)][s.results.length]
const okCount = (s: S) => s.results.filter(r => r.ok).length

function nextLeader(s: S) { s.leader = (s.leader + 1) % n(s); s.team = []; s.votes = {}; s.phase = 'propose' }
function end(s: S, w: 'good' | 'evil', why: string) { s.winner = w; s.why = why; s.phase = 'end' }

function afterQuest(s: S) {
  const fails = s.results.length - okCount(s)
  if (fails >= 3) return end(s, 'evil', 'ภารกิจล้ม 3 ครั้ง')
  if (okCount(s) >= 3) { s.phase = 'assassin'; return }
  if (s.lady && [2, 3, 4].includes(s.results.length)) { s.phase = 'lady'; return }
  nextLeader(s)
}

const logic: GameLogic<S> = {
  id: 'avalon', title: 'ตำนานอัศวินพิชิตไส้ศึก', icon: 'swords', min: 5, max: 10,
  blurb: 'ฝ่ายดีต้องทำภารกิจสำเร็จ 3 ครั้ง ฝ่ายร้ายแฝงตัวอยู่ในทีมแล้วทำให้ภารกิจล้ม เมอร์ลินรู้ตัวคนร้ายแต่ต้องไม่ให้ใครจับได้',
  options: [
    { key: 'percival', label: RN.percival, type: 'bool', def: true },
    { key: 'morgana', label: RN.morgana, type: 'bool', def: true },
    { key: 'mordred', label: RN.mordred, type: 'bool', def: false },
    { key: 'oberon', label: RN.oberon, type: 'bool', def: false },
    { key: 'lady', label: 'เทพธิดาแห่งทะเลสาบ', type: 'bool', def: false, hint: 'แนะนำ 7 คนขึ้นไป' },
  ],
  check(nn, o) {
    const ev = EVIL_N[nn]
    if (!ev) return null
    const sp = 1 + ['morgana', 'mordred', 'oberon'].filter(k => o[k]).length
    if (sp > ev) return `ฝ่ายร้ายมี ${ev} คน แต่เลือกบทฝ่ายร้ายไว้ ${sp} บท`
    if (nn === 5 && o.percival && !o.morgana && !o.mordred) return 'เล่น 5 คนแล้วใช้เพอร์ซิวัล ต้องมีมอร์กานาหรือมอร์เดรดด้วย'
    return null
  },
  setup(players, o, _d, ctx) {
    const ids = players.map(p => p.id)
    const ev = EVIL_N[ids.length]
    const evil: Role[] = ['assassin', ...(['morgana', 'mordred', 'oberon'] as Role[]).filter(r => o[r])]
    while (evil.length < ev) evil.push('minion')
    const good: Role[] = ['merlin', ...(o.percival ? (['percival'] as Role[]) : [])]
    while (good.length < ids.length - ev) good.push('loyal')
    const roles = shuffled([...good, ...evil], ctx.rnd)
    const leader = Math.floor(ctx.rnd() * ids.length)
    return {
      ids, role: Object.fromEntries(ids.map((id, i) => [id, roles[i]])), leader, phase: 'propose', team: [], votes: {}, last: null, rejects: 0,
      results: [], cards: {}, lady: o.lady ? ids[(leader - 1 + ids.length) % ids.length] : null, ladyUsed: [], seen: {}, winner: '', why: '', shot: null, log: [],
    }
  },
  act(s, by, a, ctx) {
    if (s.phase === 'end') return 'เกมจบแล้ว'
    const leader = s.ids[s.leader]
    if (a.t === 'team') {
      if (s.phase !== 'propose' || by !== leader) return 'คุณไม่ใช่หัวหน้า'
      const team: string[] = [...new Set<string>(a.ids ?? [])].filter(id => s.ids.includes(id))
      if (team.length !== sizeNow(s)) return `ต้องเลือก ${sizeNow(s)} คน`
      s.team = team; s.votes = {}; s.phase = 'vote'
      s.log.push(`${nameOf(ctx, by)} เสนอทีม: ${team.map(id => nameOf(ctx, id)).join(', ')}`); return
    }
    if (a.t === 'vote') {
      if (s.phase !== 'vote') return 'ยังไม่ถึงเวลาโหวต'
      s.votes[by] = !!a.v
      if (s.ids.every(id => id in s.votes)) {
        const yes = Object.values(s.votes).filter(Boolean).length
        const ok = yes > n(s) / 2
        s.last = { team: s.team, votes: s.votes, ok }
        s.log.push(`โหวตทีม: เห็นด้วย ${yes} ไม่เห็นด้วย ${n(s) - yes} · ${ok ? 'ผ่าน' : 'ไม่ผ่าน'}`)
        if (ok) { s.rejects = 0; s.cards = {}; s.phase = 'quest'; return }
        s.rejects++
        if (s.rejects >= 5) return end(s, 'evil', 'โหวตไม่ผ่าน 5 ครั้งติด')
        nextLeader(s)
      }
      return
    }
    if (a.t === 'quest') {
      if (s.phase !== 'quest' || !s.team.includes(by)) return 'คุณไม่ได้อยู่ในทีม'
      if (by in s.cards) return 'ลงการ์ดไปแล้ว'
      const ok = isEvil(s.role[by]) ? !!a.ok : true
      s.cards[by] = ok
      if (s.team.every(id => id in s.cards)) {
        const fails = Object.values(s.cards).filter(v => !v).length
        const ok2 = fails < needFails(n(s), s.results.length)
        s.results.push({ ok: ok2, fails })
        s.log.push(`ภารกิจ ${s.results.length}: ${ok2 ? 'สำเร็จ' : 'ล้มเหลว'} (การ์ดล้มเหลว ${fails} ใบ)`)
        afterQuest(s)
      }
      return
    }
    if (a.t === 'lady') {
      if (s.phase !== 'lady' || by !== s.lady) return 'คุณไม่ได้ถือเทพธิดาแห่งทะเลสาบ'
      if (a.id === by || !s.ids.includes(a.id) || s.ladyUsed.includes(a.id)) return 'เลือกคนที่ยังไม่เคยถือโทเค็น'
      ;(s.seen[by] ??= []).push(`${nameOf(ctx, a.id)} เป็นฝ่าย${isEvil(s.role[a.id]) ? 'ร้าย' : 'ดี'}`)
      s.log.push(`${nameOf(ctx, by)} ใช้เทพธิดาแห่งทะเลสาบดู ${nameOf(ctx, a.id)}`)
      s.ladyUsed.push(by); s.lady = a.id
      nextLeader(s); return
    }
    if (a.t === 'shoot') {
      if (s.phase !== 'assassin' || s.role[by] !== 'assassin') return 'เฉพาะมือสังหาร'
      if (!s.ids.includes(a.id) || isEvil(s.role[a.id])) return 'เลือกคนที่คิดว่าเป็นเมอร์ลิน'
      s.shot = a.id
      if (s.role[a.id] === 'merlin') end(s, 'evil', `มือสังหารชี้ถูก ${nameOf(ctx, a.id)} คือเมอร์ลิน`)
      else end(s, 'good', `มือสังหารชี้ ${nameOf(ctx, a.id)} ผิดตัว`)
      return
    }
    if (by === HOST) return 'จอกลางไม่มีอะไรต้องกดตอนนี้'
    return 'ทำแบบนี้ไม่ได้'
  },
  pub(s, ctx: Ctx) {
    const end = s.phase === 'end'
    return {
      ids: s.ids, leader: s.ids[s.leader], phase: s.phase, team: s.team, size: s.results.length < 5 ? sizeNow(s) : 0,
      voted: Object.keys(s.votes), last: s.last, rejects: s.rejects, results: s.results, questIn: Object.keys(s.cards),
      sizes: SIZES[n(s)], need2: n(s) >= 7, lady: s.lady, ladyUsed: s.ladyUsed, winner: s.winner, why: s.why, shot: s.shot, log: s.log,
      roles: end ? s.role : null, n: ctx.players.length,
    }
  },
  priv(s, pid) {
    const r = s.role[pid]
    const evilIds = s.ids.filter(id => isEvil(s.role[id]))
    let sees: string[] = []
    let seeText = ''
    if (r === 'merlin') { sees = evilIds.filter(id => s.role[id] !== 'mordred'); seeText = 'ฝ่ายร้ายที่คุณเห็น' }
    else if (r === 'percival') { sees = shuffled(s.ids.filter(id => ['merlin', 'morgana'].includes(s.role[id])), () => 0.42); seeText = 'เมอร์ลิน (หรือมอร์กานา)' }
    else if (isEvil(r) && r !== 'oberon') { sees = evilIds.filter(id => id !== pid && s.role[id] !== 'oberon'); seeText = 'พวกฝ่ายร้ายด้วยกัน' }
    return { role: r, evil: isEvil(r), sees, seeText, lady: s.seen[pid] ?? [] }
  },
}

function Board({ g }: { g: any }) {
  return (
    <>
      <div className="av-quests">
        {g.sizes.map((sz: number, i: number) => {
          const r = g.results[i]
          return (
            <div key={i} className={'av-q' + (r ? (r.ok ? ' ok' : ' bad') : '') + (i === g.results.length && g.phase !== 'end' ? ' cur' : '')}>
              <div><b>{r ? (r.ok ? 'สำเร็จ' : 'ล้ม') : sz}</b><br /><small>{r ? `ล้ม ${r.fails}` : `ภารกิจ ${i + 1}${i === 3 && g.need2 ? ' · ล้ม 2 ใบ' : ''}`}</small></div>
            </div>
          )
        })}
      </div>
      <div className="av-rej"><small className="muted">โหวตไม่ผ่านติดกัน</small>{[0, 1, 2, 3, 4].map(i => <i key={i} className={i < g.rejects ? 'on' : ''} />)}</div>
    </>
  )
}

function Screen({ g }: ScreenProps) {
  const name = useName()
  const { players } = useUi()
  return (
    <div className="bg-stage center">
      <Board g={g} />
      <div className="bg-chips">
        {players.map(p => (
          <Chip key={p.id} id={p.id} tone={g.team.includes(p.id) ? 'ink' : undefined}>
            {g.leader === p.id && <small>หัวหน้า</small>}{g.lady === p.id && <small>ทะเลสาบ</small>}
          </Chip>
        ))}
      </div>
      {g.phase === 'propose' && <p className="h2">{name(g.leader)} เลือกทีม {g.size} คน</p>}
      {g.phase === 'vote' && <p className="h2">ทุกคนโหวตทีมนี้บนมือถือ {g.voted.length}/{players.length}</p>}
      {g.phase === 'quest' && <p className="h2">ทีมกำลังทำภารกิจ {g.questIn.length}/{g.team.length}</p>}
      {g.phase === 'lady' && <p className="h2">{name(g.lady)} ใช้เทพธิดาแห่งทะเลสาบ</p>}
      {g.phase === 'assassin' && <p className="h2">ฝ่ายดีทำภารกิจสำเร็จ 3 ครั้ง ฝ่ายร้ายปรึกษากัน แล้วมือสังหารชี้ตัวเมอร์ลิน</p>}
      {g.last && g.phase !== 'end' && (
        <p className="small muted">โหวตล่าสุด ({g.last.ok ? 'ผ่าน' : 'ไม่ผ่าน'}): เห็นด้วย {Object.entries(g.last.votes).filter(([, v]) => v).map(([k]) => name(k)).join(', ') || '-'} · ไม่เห็นด้วย {Object.entries(g.last.votes).filter(([, v]) => !v).map(([k]) => name(k)).join(', ') || '-'}</p>
      )}
      {g.phase === 'end' && <>
        <h1 className="h1">{g.winner === 'good' ? 'ฝ่ายดีชนะ' : 'ฝ่ายร้ายชนะ'}</h1><p className="h3">{g.why}</p>
        <div className="ww-cards">{players.map(p => <div key={p.id} className={'ww-card' + (isEvil(g.roles[p.id]) ? ' dead' : ' win')}><b>{p.name}</b><span>{RN[g.roles[p.id] as Role]}</span></div>)}</div>
      </>}
      <Log lines={g.log} />
    </div>
  )
}

function Phone({ g, me, act }: PhoneProps) {
  const { myId, players } = useUi()
  const name = useName()
  const [pick, setPick] = useState<string[]>([])
  const all = players.map(p => p.id)
  return (
    <div className="bg-stack">
      <Hold label="กดค้างเพื่อดูบทของคุณ">
        <span className="ww-role"><b>{RN[me.role as Role]}</b><small>ฝ่าย{me.evil ? 'ร้าย' : 'ดี'} · {RD[me.role as Role]}</small></span>
        {me.seeText && <p className="small">{me.seeText}: {me.sees.map(name).join(', ') || 'ไม่มี'}</p>}
        {me.lady.map((x: string, i: number) => <p key={i} className="small">{x}</p>)}
      </Hold>
      {g.phase === 'propose' && (g.leader === myId ? (
        <Section title={`คุณเป็นหัวหน้า เลือกทีม ${g.size} คน`}>
          <PickPlayer ids={all} picked={pick} onPick={id => setPick(x => x.includes(id) ? x.filter(y => y !== id) : [...x, id].slice(-g.size))} />
          <button className="btn btn-pri" disabled={pick.length !== g.size} onClick={() => { act({ t: 'team', ids: pick }); setPick([]) }}>เสนอทีม</button>
        </Section>
      ) : <Section title="รอหัวหน้าเลือกทีม"><p className="muted">{name(g.leader)} กำลังเลือก</p></Section>)}
      {g.phase === 'vote' && (
        <Section title={'ทีม: ' + g.team.map(name).join(', ')}>
          {g.voted.includes(myId) ? <p className="muted">โหวตแล้ว รอคนอื่น</p> : (
            <div className="bg-row"><button className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'vote', v: true })}>เห็นด้วย</button><button className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'vote', v: false })}>ไม่เห็นด้วย</button></div>
          )}
        </Section>
      )}
      {g.phase === 'quest' && (g.team.includes(myId) ? (
        <Section title="ทำภารกิจ (ลับ)">
          {g.questIn.includes(myId) ? <p className="muted">ลงการ์ดแล้ว</p> : (
            <div className="bg-row">
              <button className="btn btn-sec btn-lg grow" onClick={() => act({ t: 'quest', ok: true })}>สำเร็จ</button>
              <button className="btn btn-sec btn-lg grow" disabled={!me.evil} onClick={() => act({ t: 'quest', ok: false })}>ล้มเหลว</button>
            </div>
          )}
          {!me.evil && <p className="small muted">ฝ่ายดีลงได้แค่สำเร็จ</p>}
        </Section>
      ) : <Section title="ทีมกำลังทำภารกิจ"><p className="muted">รอผล</p></Section>)}
      {g.phase === 'lady' && g.lady === myId && (
        <Section title="ดูฝ่ายของ 1 คน"><PickPlayer ids={all.filter(id => id !== myId && !g.ladyUsed.includes(id))} onPick={id => act({ t: 'lady', id })} /></Section>
      )}
      {g.phase === 'assassin' && me.role === 'assassin' && (
        <Section title="ชี้ตัวเมอร์ลิน (ปรึกษาพวกเดียวกันได้)"><PickPlayer ids={all.filter(id => id !== myId && !me.sees.includes(id))} onPick={id => act({ t: 'shoot', id })} /></Section>
      )}
      {g.phase === 'end' && <Section title={g.winner === 'good' ? 'ฝ่ายดีชนะ' : 'ฝ่ายร้ายชนะ'}><p>{g.why}</p></Section>}
    </div>
  )
}

const mod: GameMod = {
  logic, Screen, Phone, look: true,
  narrate: (g, name) =>
    g.phase === 'propose' ? 'หัวหน้า ' + name(g.leader) + ' เลือกคนไปทำภารกิจ ' + g.size + ' คน'
    : g.phase === 'vote' ? 'ทุกคนโหวต เห็นด้วย หรือไม่เห็นด้วยกับทีม ' + g.team.map(name).join(' ') + ' บนมือถือ'
    : g.phase === 'quest' ? 'ทีม ' + g.team.map(name).join(' ') + ' ทำภารกิจลับบนมือถือ'
    : g.phase === 'lady' ? name(g.lady) + ' ถือตะเกียง เลือกคนที่จะดูฝ่าย'
    : g.phase === 'assassin' ? 'ฝ่ายดีทำภารกิจสำเร็จสามครั้ง ฝ่ายร้ายปรึกษากัน แล้วมือสังหารชี้ตัวเมอร์ลิน'
    : g.phase === 'end' ? (g.winner === 'good' ? 'ฝ่ายดีชนะ ' : 'ฝ่ายร้ายชนะ ') + g.why : '',
  howto: [
    'ทุกคนได้บทลับ ฝ่ายดีหรือฝ่ายร้าย ฝ่ายร้ายรู้จักกันเอง เมอร์ลินรู้ว่าใครร้าย',
    'หัวหน้าเลือกทีม ทุกคนโหวต เสียงข้างมากผ่าน ไม่ผ่าน 5 ครั้งติด ฝ่ายร้ายชนะ',
    'ทีมลงการ์ดลับ ฝ่ายดีลงสำเร็จเท่านั้น มีล้มเหลว 1 ใบ ภารกิจล้ม (ภารกิจ 4 ตอน 7 คนขึ้นไปต้อง 2 ใบ)',
    'สำเร็จ 3 ครั้ง มือสังหารยังชี้เมอร์ลินได้ ชี้ถูกฝ่ายร้ายชนะ',
  ],
}
export default mod
