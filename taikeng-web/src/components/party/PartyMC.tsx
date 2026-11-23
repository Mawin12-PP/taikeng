'use client'
import { useEffect, useRef, useState } from 'react'
import Link from 'next/link'
import { Icon } from '../Icon'
import { QrCode } from './QrCode'
import { joinRoom, LEVELS, loadBank, newRoomCode, type BankCat, type BankQ, type PartyRoom, type PubState, type Team } from '@/lib/party'

type Cell = { q: BankQ; done: boolean; winner?: number }
type McCat = { id: string; title: string; icon: string; cells: Cell[] } // cells in LEVELS order
type McState = {
  code: string
  cats: McCat[]
  phase: PubState['phase']
  cur?: { cat: number; level: number }
  winner?: number
  teams: Team[]
}

const SAVE_KEY = 'tk-party-mc'
const SEEN_KEY = 'tk-party-seen' // ids of questions already opened on this phone, so the next games pick others
const DEFAULT_CATS = 5

function readJson<T>(key: string): T | null {
  try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : null } catch { return null }
}
function writeJson(key: string, v: unknown) {
  try { if (v == null) localStorage.removeItem(key); else localStorage.setItem(key, JSON.stringify(v)) } catch {}
}
const seen = () => new Set(readJson<string[]>(SEEN_KEY) ?? [])
function markSeen(id: string) {
  const list = (readJson<string[]>(SEEN_KEY) ?? []).filter(x => x !== id)
  writeJson(SEEN_KEY, [...list, id].slice(-1000))
}

// a question from the pool: unseen first, never one already on this board
function pickQ(pool: BankQ[], avoid: Set<string>): BankQ {
  const s = seen()
  const open = pool.filter(q => !avoid.has(q.id))
  const fresh = open.filter(q => !s.has(q.id))
  const from = fresh.length ? fresh : open.length ? open : pool
  return from[Math.floor(Math.random() * from.length)]
}

function pub(s: McState): PubState {
  const cur = s.cur ? s.cats[s.cur.cat]?.cells[s.cur.level] : undefined
  const open = s.phase === 'question' || s.phase === 'reveal'
  return {
    v: 2,
    phase: s.phase,
    board: s.cats.map(c => ({ id: c.id, title: c.title, icon: c.icon, cells: c.cells.map((x, i) => ({ points: LEVELS[i].points, done: x.done, winner: x.winner })) })),
    cur: open && s.cur && cur ? { cat: s.cur.cat, level: s.cur.level, text: cur.q.q } : undefined,
    answer: s.phase === 'reveal' && cur ? { answer: cur.q.a, note: cur.q.note } : undefined,
    winner: s.phase === 'reveal' ? s.winner : undefined,
    teams: s.teams,
  }
}

const shuffled = <T,>(a: T[]) => a.map(x => [Math.random(), x] as const).sort((p, q) => p[0] - q[0]).map(p => p[1])

/* ---------- setup ---------- */
function Setup({ onCreate }: { onCreate: (cats: BankCat[], teams: string[]) => void }) {
  const [bank, setBank] = useState<BankCat[] | null>(null)
  const [err, setErr] = useState('')
  const [picked, setPicked] = useState<string[]>([])
  const [teams, setTeams] = useState<string[]>(['ทีม 1', 'ทีม 2'])

  useEffect(() => {
    loadBank()
      .then(b => { setBank(b); setPicked(shuffled(b).slice(0, DEFAULT_CATS).map(c => c.id)) })
      .catch(e => setErr(e?.message ?? 'โหลดคลังคำถามไม่สำเร็จ'))
  }, [])

  const toggle = (id: string) => setPicked(p => (p.includes(id) ? p.filter(x => x !== id) : [...p, id]))
  const create = () => {
    if (!bank) return
    const cats = picked.map(id => bank.find(c => c.id === id)).filter((c): c is BankCat => !!c)
    onCreate(cats, teams.map((t, i) => t.trim() || 'ทีม ' + (i + 1)))
  }

  return (
    <div className="party-mc">
      <div className="party-top">
        <Link href="/party/quiz" className="icon-btn" aria-label="กลับ"><Icon name="back" /></Link>
        <div className="grow"><h1 className="h3">ตั้งค่าเกม MC</h1><p className="muted small">เลือกหมวดบนกระดาน และตั้งชื่อทีม</p></div>
      </div>

      <div>
        <span className="lbl">หมวดคำถาม ({picked.length} หมวด · {picked.length * LEVELS.length} ข้อบนกระดาน)</span>
        {err && <p className="note warn"><Icon name="alert" size={16} />{err}</p>}
        {!bank && !err && <div className="spinner" />}
        {bank && (
          <>
            <div className="chips">
              {bank.map(c => (
                <button key={c.id} type="button" className="chip" aria-pressed={picked.includes(c.id)} onClick={() => toggle(c.id)}>
                  <Icon name={c.icon} size={14} />{c.title}
                </button>
              ))}
            </div>
            <div className="party-row">
              <button type="button" className="btn btn-ghost" onClick={() => setPicked(shuffled(bank).slice(0, DEFAULT_CATS).map(c => c.id))}><Icon name="shuffle" size={16} />สุ่ม {DEFAULT_CATS} หมวด</button>
              <button type="button" className="btn btn-ghost" onClick={() => setPicked(bank.map(c => c.id))}>เลือกทั้งหมด</button>
              <button type="button" className="btn btn-ghost" onClick={() => setPicked([])}>ล้าง</button>
            </div>
          </>
        )}
        <p className="how">แต่ละหมวดมี 3 ระดับ: ง่าย 100 · กลาง 200 · ยาก 300 คะแนน ระบบจะเลือกคำถามที่ยังไม่เคยเปิดในเครื่องนี้ก่อน</p>
      </div>

      <div>
        <span className="lbl">ทีมหรือผู้เล่น ({teams.length})</span>
        <div className="party-teams-edit">
          {teams.map((t, i) => (
            <div key={i} className="party-team-row">
              <input className="input" value={t} maxLength={20} aria-label={'ชื่อทีมที่ ' + (i + 1)} onChange={e => setTeams(ts => ts.map((x, j) => (j === i ? e.target.value : x)))} />
              <button type="button" className="icon-btn" aria-label={'ลบ ' + t} disabled={teams.length <= 1} onClick={() => setTeams(ts => ts.filter((_, j) => j !== i))}><Icon name="x" size={18} /></button>
            </div>
          ))}
          {teams.length < 8 && (
            <button type="button" className="btn btn-sec" onClick={() => setTeams(ts => [...ts, 'ทีม ' + (ts.length + 1)])}><Icon name="plus" size={16} />เพิ่มทีม</button>
          )}
        </div>
      </div>

      <button className="btn btn-pri btn-lg" onClick={create} disabled={!bank || !picked.length}>
        <Icon name="users" size={18} />สร้างห้อง
      </button>
    </div>
  )
}

/* ---------- MC controller ---------- */
export function PartyMC() {
  const [s, setS] = useState<McState | null>(null)
  const [resume, setResume] = useState<McState | null>(null)
  const [screens, setScreens] = useState(0)
  const [live, setLive] = useState(true)
  const [bank, setBank] = useState<BankCat[] | null>(null)
  const room = useRef<PartyRoom | null>(null)
  const sRef = useRef<McState | null>(null)
  sRef.current = s

  useEffect(() => {
    const r = readJson<McState>(SAVE_KEY)
    if (r && r.phase !== 'end' && Array.isArray(r.cats)) setResume(r)
    loadBank().then(setBank).catch(() => {})
  }, [])

  // room connection follows the room code
  const code = s?.code
  useEffect(() => {
    if (!code) return
    const r = joinRoom(code, 'mc')
    room.current = r
    setLive(r.live)
    const push = () => { if (sRef.current) r.send('state', pub(sRef.current)) }
    r.on('hello', push)
    r.on('_ready', push)
    r.onPeers(k => { setScreens(k); push() })
    return () => { r.close(); room.current = null }
  }, [code])

  // every change goes to the screen and to this phone's storage
  useEffect(() => {
    if (!s) return
    writeJson(SAVE_KEY, s)
    room.current?.send('state', pub(s))
  }, [s])

  const update = (f: (x: McState) => McState) => setS(x => (x ? f(x) : x))

  const create = (cats: BankCat[], names: string[]) => {
    const used = new Set<string>()
    const board: McCat[] = cats.map(c => ({
      id: c.id, title: c.title, icon: c.icon,
      cells: LEVELS.map(l => { const q = pickQ(c.levels[l.key], used); used.add(q.id); return { q, done: false } }),
    }))
    setS({ code: newRoomCode(), cats: board, phase: 'lobby', teams: names.map(name => ({ name, score: 0 })) })
  }

  if (!s) {
    if (resume) {
      const left = resume.cats.reduce((n, c) => n + c.cells.filter(x => !x.done).length, 0)
      return (
        <div className="party-mc party-center">
          <Icon name="users" size={36} />
          <h1 className="h3">มีห้อง {resume.code} ค้างอยู่</h1>
          <p className="muted">{resume.cats.length} หมวด · เหลือ {left} ข้อ</p>
          <button className="btn btn-pri btn-lg" onClick={() => { setS(resume); setResume(null) }}>กลับเข้าห้องเดิม</button>
          <button className="btn btn-sec" onClick={() => { writeJson(SAVE_KEY, null); setResume(null) }}>เริ่มห้องใหม่</button>
        </div>
      )
    }
    return <Setup onCreate={create} />
  }

  const total = s.cats.length * LEVELS.length
  const left = s.cats.reduce((n, c) => n + c.cells.filter(x => !x.done).length, 0)
  const cat = s.cur ? s.cats[s.cur.cat] : undefined
  const cell = s.cur && cat ? cat.cells[s.cur.level] : undefined
  const lv = s.cur ? LEVELS[s.cur.level] : undefined
  const screenUrl = (typeof window !== 'undefined' ? window.location.origin : '') + '/party/quiz/screen?room=' + s.code

  const open = (ci: number, li: number) => {
    markSeen(s.cats[ci].cells[li].q.id)
    update(x => ({ ...x, phase: 'question', cur: { cat: ci, level: li }, winner: undefined }))
  }
  const setCell = (x: McState, patch: Partial<Cell>) => ({
    ...x,
    cats: x.cats.map((c, ci) => (ci !== x.cur?.cat ? c : { ...c, cells: c.cells.map((k, li) => (li === x.cur?.level ? { ...k, ...patch } : k)) })),
  })
  const award = (i: number) => update(x => ({
    ...setCell(x, { done: true, winner: i }),
    phase: 'reveal', winner: i,
    teams: x.teams.map((t, j) => (j === i && x.cur ? { ...t, score: t.score + LEVELS[x.cur.level].points } : t)),
  }))
  const nobody = () => update(x => ({ ...setCell(x, { done: true, winner: -1 }), phase: 'reveal', winner: -1 }))
  const back = () => update(x => ({ ...x, phase: x.cats.every(c => c.cells.every(k => k.done)) ? 'end' : 'board', cur: undefined, winner: undefined }))
  const cancel = () => update(x => ({ ...x, phase: 'board', cur: undefined }))
  const swap = () => {
    if (!bank || !s.cur || !cell) return
    const src = bank.find(c => c.id === cat?.id)
    if (!src) return
    const onBoard = new Set(s.cats.flatMap(c => c.cells.map(k => k.q.id)))
    const q = pickQ(src.levels[LEVELS[s.cur.level].key], onBoard)
    if (q.id === cell.q.id) return
    markSeen(q.id)
    update(x => setCell(x, { q }))
  }
  const adjust = (i: number, d: number) => update(x => ({ ...x, teams: x.teams.map((t, j) => (j === i ? { ...t, score: t.score + d } : t)) }))
  const close = () => { if (confirm('ปิดห้องนี้? คะแนนจะหายไป')) { writeJson(SAVE_KEY, null); setS(null) } }
  const pool = bank && cat && s.cur ? bank.find(c => c.id === cat.id)?.levels[LEVELS[s.cur.level].key] ?? [] : []
  const canSwap = pool.some(q => !s.cats.some(c => c.cells.some(k => k.q.id === q.id)))

  return (
    <div className="party-mc">
      <div className="party-top">
        <span className="ic-tile" style={{ background: 'var(--accent)' }}><Icon name="board" size={20} /></span>
        <div className="grow">
          <b>ห้อง <span className="mono">{s.code}</span></b>
          <p className="muted small">{screens > 0 ? 'จอกลางเชื่อมแล้ว' : 'ยังไม่มีจอกลาง'} · เหลือ {left}/{total} ข้อ</p>
        </div>
        <button className="icon-btn" onClick={close} aria-label="ปิดห้อง" title="ปิดห้อง"><Icon name="x" /></button>
      </div>
      {!live && <p className="note warn"><Icon name="alert" size={16} />โหมดทดสอบ: ยังไม่ได้ตั้งค่า Supabase จอกลางต้องเปิดในเบราว์เซอร์เดียวกันเท่านั้น</p>}

      {s.phase === 'lobby' && (
        <div className="card party-lobby">
          <p className="muted">สแกน QR ด้วยเครื่องที่จะเป็นจอกลาง หรือเปิดหน้าจอกลางแล้วใส่รหัสห้อง</p>
          <QrCode text={screenUrl} size={200} label={'QR เปิดจอกลางห้อง ' + s.code} />
          <p className="party-code">{s.code}</p>
          <p className="small mono party-url">{screenUrl}</p>
          <button className="btn btn-sec" onClick={() => navigator.clipboard?.writeText(screenUrl)}>คัดลอกลิงก์จอกลาง</button>
          <p className="small muted">{s.cats.map(c => c.title).join(' · ')}</p>
          <button className="btn btn-pri btn-lg" onClick={() => update(x => ({ ...x, phase: 'board' }))}><Icon name="play" size={18} />เริ่มเกม</button>
        </div>
      )}

      {s.phase === 'board' && (
        <>
          <span className="lbl">แตะช่องที่ผู้เล่นเลือก</span>
          <div className="party-mc-board">
            {s.cats.map((c, ci) => (
              <div key={c.id} className="party-mc-cat">
                <span className="party-mc-cat-t"><Icon name={c.icon} size={16} />{c.title}</span>
                {c.cells.map((k, li) => (
                  <button key={li} type="button" className={'party-cell-btn' + (k.done ? ' done' : '')} disabled={k.done} onClick={() => open(ci, li)}
                    aria-label={c.title + ' ' + LEVELS[li].points + (k.done ? ' เปิดแล้ว' : '')}>
                    {k.done ? (k.winner != null && k.winner >= 0 ? s.teams[k.winner]?.name : '-') : LEVELS[li].points}
                  </button>
                ))}
              </div>
            ))}
          </div>
          <button className="btn btn-ghost" onClick={() => { if (confirm('จบเกมเลย? ช่องที่เหลือจะไม่ถูกเปิด')) update(x => ({ ...x, phase: 'end' })) }}>จบเกม</button>
        </>
      )}

      {(s.phase === 'question' || s.phase === 'reveal') && cat && cell && lv && (
        <>
          <div className="card party-q">
            <p className="small muted"><Icon name={cat.icon} size={14} /> {cat.title} · {lv.label} {lv.points} คะแนน</p>
            <p className="party-q-text">{cell.q.q}</p>
          </div>
          <div className="party-answer" aria-live="polite">
            <span className="small">เฉลย</span>
            <b>{cell.q.a}</b>
            {cell.q.note && <span className="small">{cell.q.note}</span>}
          </div>

          {s.phase === 'question' && (
            <>
              <span className="lbl">ใครตอบถูก (+{lv.points})</span>
              <div className="party-award">
                {s.teams.map((t, i) => <button key={i} type="button" className="btn btn-pri" onClick={() => award(i)}><Icon name="check" size={16} />{t.name}</button>)}
              </div>
              <button type="button" className="btn btn-sec" onClick={nobody}><Icon name="skip" size={16} />ไม่มีใครตอบได้ เปิดเฉลย</button>
              <div className="party-row">
                <button type="button" className="btn btn-ghost" onClick={swap} disabled={!canSwap}><Icon name="shuffle" size={16} />เปลี่ยนคำถาม</button>
                <button type="button" className="btn btn-ghost" onClick={cancel}><Icon name="back" size={16} />กลับกระดาน (ไม่นับข้อนี้)</button>
              </div>
            </>
          )}

          {s.phase === 'reveal' && (
            <>
              <p className="note"><Icon name={s.winner != null && s.winner >= 0 ? 'check' : 'skip'} size={16} />
                {s.winner != null && s.winner >= 0 ? s.teams[s.winner].name + ' ได้ ' + lv.points + ' คะแนน' : 'ไม่มีใครได้คะแนน'} · จอกลางแสดงเฉลยแล้ว
              </p>
              <button className="btn btn-pri btn-lg" onClick={back}>
                {left > 0 ? <>กลับกระดาน<Icon name="board" size={18} /></> : <>ดูผลรวม<Icon name="trophy" size={18} /></>}
              </button>
            </>
          )}
        </>
      )}

      {s.phase === 'end' && (
        <div className="card party-lobby">
          <Icon name="trophy" size={36} />
          <h2 className="h3">จบเกม</h2>
          <p className="muted">จอกลางแสดงอันดับแล้ว</p>
          <button className="btn btn-pri btn-lg" onClick={() => { writeJson(SAVE_KEY, null); setS(null) }}>เล่นเกมใหม่</button>
        </div>
      )}

      <div>
        <span className="lbl">คะแนน (ปุ่ม +/- ครั้งละ 100)</span>
        <div className="party-score-edit">
          {s.teams.map((t, i) => (
            <div key={i} className="party-team-row">
              <span className="grow">{t.name}</span>
              <button type="button" className="icon-btn" aria-label={'ลด 100 คะแนน ' + t.name} onClick={() => adjust(i, -100)}><Icon name="minus" size={16} /></button>
              <b className="mono party-score-n">{t.score}</b>
              <button type="button" className="icon-btn" aria-label={'เพิ่ม 100 คะแนน ' + t.name} onClick={() => adjust(i, 100)}><Icon name="plus" size={16} /></button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
