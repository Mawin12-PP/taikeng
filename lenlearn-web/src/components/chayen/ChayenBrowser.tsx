'use client'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { Drips, Sparkle } from '@/components/Deco'
import { ChayenPlay } from './ChayenPlay'
import { countFor, KIND_ICON, KIND_TH, LEVEL_PICKS, loadDecks, type Deck, type LevelPick } from '@/lib/chayen'

const TIMES = [60, 90, 120]

function readPrefs(): { time: number; pick: LevelPick } {
  try { return { time: 60, pick: 'all', ...JSON.parse(localStorage.getItem('ll.chayen.prefs') ?? '{}') } } catch { return { time: 60, pick: 'all' } }
}

/* deck setup: round length and difficulty, Enter starts */
function DeckSheet({ deck, onClose, onStart }: { deck: Deck; onClose: () => void; onStart: (time: number, pick: LevelPick) => void }) {
  const [time, setTime] = useState(60)
  const [pick, setPick] = useState<LevelPick>('all')
  useEffect(() => { const p = readPrefs(); setTime(p.time); setPick(p.pick) }, [])
  const n = countFor(deck, pick)
  const start = () => {
    if (!n) return
    try { localStorage.setItem('ll.chayen.prefs', JSON.stringify({ time, pick })) } catch {}
    onStart(time, pick)
  }
  const startRef = useRef(start)
  startRef.current = start
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      else if (e.key === 'Enter' && !e.repeat) { e.preventDefault(); startRef.current() }
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [onClose])
  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label={'ตั้งค่า ' + deck.title} onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="sheet">
        <span className="grab" />
        <div className="sheet-h">
          <span className="ic-tile cy-tile"><Icon name={KIND_ICON[deck.kind]} size={22} /></span>
          <div className="grow"><h2 className="h3">{deck.title}</h2><p className="muted small">{deck.groupTitle} · {KIND_TH[deck.kind]}</p></div>
          <button className="icon-btn" onClick={onClose} aria-label="ปิด (Esc)" title="ปิด · Esc"><Icon name="x" /></button>
        </div>
        <p className="how">
          คนทายถือเครื่องแนบหน้าผาก หันจอให้เพื่อนเห็น แล้วเพื่อน{deck.kind === 'act' ? 'ทำท่า' : deck.kind === 'sound' ? 'เลียนเสียง' : 'ใบ้'}ให้ทาย
          ทายถูก <b>คว่ำจอลง</b> · ข้าม <b>หงายจอขึ้น</b> (ไม่มีเซ็นเซอร์ใช้ปุ่มบนจอหรือคีย์บอร์ดได้)
        </p>
        <div>
          <span className="lbl">เวลาต่อรอบ (วินาที)</span>
          <div className="seg3">{TIMES.map(t => <button key={t} type="button" aria-pressed={time === t} onClick={() => setTime(t)}>{t}</button>)}</div>
        </div>
        <div>
          <span className="lbl">ระดับคำ</span>
          <div className="seg3 seg3-txt">
            {LEVEL_PICKS.map(l => <button key={l.v} type="button" aria-pressed={pick === l.v} disabled={!countFor(deck, l.v)} onClick={() => setPick(l.v)}>{l.label}<small>{countFor(deck, l.v)}</small></button>)}
          </div>
        </div>
        <button className="btn btn-pri btn-lg" onClick={start} disabled={!n}><Icon name="play" size={18} />เริ่มเล่น<em className="kbd">Enter</em></button>
      </div>
    </div>
  )
}

export function ChayenBrowser() {
  const [data, setData] = useState<{ sample: boolean; decks: Deck[] } | null>(null)
  const [err, setErr] = useState(false)
  const [group, setGroup] = useState('all')
  const [open, setOpen] = useState<Deck | null>(null)
  const [play, setPlay] = useState<{ deck: Deck; time: number; pick: LevelPick } | null>(null)
  useEffect(() => { loadDecks().then(setData).catch(() => setErr(true)) }, [])
  const groups = useMemo(() => {
    const m = new Map<string, string>()
    for (const d of data?.decks ?? []) if (!m.has(d.group)) m.set(d.group, d.groupTitle)
    return [...m]
  }, [data])
  const list = (data?.decks ?? []).filter(d => group === 'all' || d.group === group)

  return (
    <div>
      <div className="page-head cy-hero">
        <Drips color="#EE6A9B" shade="#C2477A" />
        <Sparkle size={26} style={{ right: 40, top: 18 }} />
        <Sparkle size={18} color="#F5B700" delay={1} style={{ right: 110, bottom: 22 }} />
        <span className="ic-tile cy-tile"><Icon name="phone" size={26} /></span>
        <div>
          <h1 className="h2">ทายคำ</h1>
          <p className="muted">เกมคำบนหัว เล่นกับเพื่อน ใช้มือถือหรือแท็บเล็ต{data ? ' · ' + data.decks.length + ' หมวด' : ''}</p>
        </div>
      </div>
      {data?.sample && <p className="note warn cy-note"><Icon name="alert" size={16} />ตอนนี้เป็นข้อมูลตัวอย่าง ข้อมูลจริงกำลังรวบรวม</p>}
      {err && <p className="note warn"><Icon name="alert" size={16} />โหลดรายการหมวดไม่ได้ ลองรีเฟรชหน้า</p>}
      {!data && !err && <div className="board-load"><div className="spinner" /></div>}
      {groups.length > 1 && (
        <nav className="seg" aria-label="กลุ่มหมวด">
          <button type="button" aria-current={group === 'all' ? 'page' : undefined} onClick={() => setGroup('all')}>ทั้งหมด</button>
          {groups.map(([id, title]) => <button key={id} type="button" aria-current={group === id ? 'page' : undefined} onClick={() => setGroup(id)}>{title}</button>)}
        </nav>
      )}
      <div className="grid-games">
        {list.map(d => (
          <button key={d.id} type="button" className="game-card" onClick={() => setOpen(d)}>
            <div className="gc-top">
              <span className="ic-tile cy-tile"><Icon name={KIND_ICON[d.kind]} size={22} /></span>
              <span className="tag">{countFor(d, 'all')} คำ</span>
            </div>
            <div><b>{d.title}</b><p>{d.groupTitle} · {KIND_TH[d.kind]}</p></div>
          </button>
        ))}
      </div>
      {open && <DeckSheet deck={open} onClose={() => setOpen(null)} onStart={(time, pick) => { setPlay({ deck: open, time, pick }); setOpen(null) }} />}
      {play && <ChayenPlay key={play.deck.id + play.time + play.pick} deck={play.deck} time={play.time} pick={play.pick} onExit={() => setPlay(null)} />}
    </div>
  )
}
