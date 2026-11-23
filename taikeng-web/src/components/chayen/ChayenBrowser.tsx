'use client'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { Drips, Sparkle, tileStyle } from '@/components/Deco'
import { ChayenPlay } from './ChayenPlay'
import { countFor, KIND_ICON, KIND_TH, LEVEL_PICKS, loadDecks, type Deck, type LevelPick } from '@/lib/chayen'

const TIMES = [60, 90, 120]

type GroupPalette = { color: string; shade: string; on: string }

const PALETTE_CYCLE: GroupPalette[] = [
  { color: 'var(--c-geo)', shade: 'var(--c-geo-s)', on: 'var(--c-geo-on)' }, // green
  { color: 'var(--c-transit)', shade: 'var(--c-transit-s)', on: 'var(--c-transit-on)' }, // blue
  { color: 'var(--c-music)', shade: 'var(--c-music-s)', on: 'var(--c-music-on)' }, // orange
  { color: 'var(--c-logo)', shade: 'var(--c-logo-s)', on: 'var(--c-logo-on)' }, // yellow
  { color: 'var(--pink)', shade: 'var(--pink-edge)', on: 'var(--ink)' }, // pink
  { color: 'var(--c-word)', shade: 'var(--c-word-s)', on: 'var(--c-word-on)' }, // purple
  { color: 'var(--c-skill)', shade: 'var(--c-skill-s)', on: 'var(--c-skill-on)' }, // teal
]

const GROUP_PALETTE: Record<string, GroupPalette> = {
  general: PALETTE_CYCLE[0],
  words: PALETTE_CYCLE[1],
  food: PALETTE_CYCLE[2],
  travel: PALETTE_CYCLE[3],
  screen: PALETTE_CYCLE[4],
  cartoon: PALETTE_CYCLE[5],
  people: PALETTE_CYCLE[6],
  music: PALETTE_CYCLE[0],
  sports: PALETTE_CYCLE[1],
  act: PALETTE_CYCLE[2],
  business: PALETTE_CYCLE[3],
  science: PALETTE_CYCLE[4],
}

function groupPalette(id: string, fallbackIndex = 0): GroupPalette {
  return GROUP_PALETTE[id] ?? PALETTE_CYCLE[fallbackIndex % PALETTE_CYCLE.length]
}

function readPrefs(): { time: number; pick: LevelPick } {
  try { return { time: 60, pick: 'all', ...JSON.parse(localStorage.getItem('tk.chayen.prefs') ?? '{}') } } catch { return { time: 60, pick: 'all' } }
}

/* deck setup: round length and difficulty, Enter starts */
function DeckSheet({ deck, onClose, onStart }: { deck: Deck; onClose: () => void; onStart: (time: number, pick: LevelPick) => void }) {
  const [time, setTime] = useState(60)
  const [pick, setPick] = useState<LevelPick>('all')
  useEffect(() => { const p = readPrefs(); setTime(p.time); setPick(p.pick) }, [])
  const n = countFor(deck, pick)
  const pal = groupPalette(deck.group)
  const start = () => {
    if (!n) return
    try { localStorage.setItem('tk.chayen.prefs', JSON.stringify({ time, pick })) } catch {}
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
          <span className="ic-tile" style={tileStyle(pal)}><Icon name={KIND_ICON[deck.kind]} size={22} /></span>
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
    const m = new Map<string, { id: string; title: string; decks: Deck[] }>()
    for (const d of data?.decks ?? []) {
      let entry = m.get(d.group)
      if (!entry) {
        entry = { id: d.group, title: d.groupTitle, decks: [] }
        m.set(d.group, entry)
      }
      entry.decks.push(d)
    }
    return [...m.values()]
  }, [data])

  const sections = group === 'all' ? groups : groups.filter(g => g.id === group)

  return (
    <div>
      <div className="page-head cy-hero">
        <Drips color="var(--pink)" shade="var(--pink-edge)" />
        <Sparkle size={22} style={{ right: 170, top: 18 }} />
        <Sparkle size={16} color="var(--mustard)" delay={1} style={{ right: 44, bottom: 20 }} />
        <div className="cy-hero-body">
          <h1 className="h2">ทายคำ</h1>
          <p className="muted">เกมคำบนหัว เล่นกับเพื่อน ใช้มือถือหรือแท็บเล็ต{data ? ' · ' + data.decks.length + ' หมวด' : ''}</p>
          <div className="cy-hero-chips">
            <span><b style={{ color: 'var(--ok)' }}>ทายถูก</b> คว่ำจอลง</span>
            <span><b style={{ color: 'var(--bad)' }}>ข้าม</b> หงายจอขึ้น</span>
          </div>
        </div>
        <div className="cy-hero-mascot" aria-hidden>
          <div className="cy-mascot-card">ไดโนเสาร์</div>
          <div className="cy-mascot-face">
            <span className="cy-eye" />
            <span className="cy-eye" />
            <span className="cy-smile" />
          </div>
        </div>
      </div>

      {data?.sample && <p className="note warn cy-note"><Icon name="alert" size={16} />ตอนนี้เป็นข้อมูลตัวอย่าง ข้อมูลจริงกำลังรวบรวม</p>}
      {err && <p className="note warn"><Icon name="alert" size={16} />โหลดรายการหมวดไม่ได้ ลองรีเฟรชหน้า</p>}
      {!data && !err && <div className="board-load"><div className="spinner" /></div>}

      {groups.length > 1 && (
        <nav className="seg" aria-label="กลุ่มหมวด">
          <button type="button" aria-current={group === 'all' ? 'page' : undefined} onClick={() => setGroup('all')}>
            <span className="ll-dot" style={{ background: 'var(--dash)' }} />ทั้งหมด
          </button>
          {groups.map((g, i) => (
            <button key={g.id} type="button" aria-current={group === g.id ? 'page' : undefined} onClick={() => setGroup(g.id)}>
              <span className="ll-dot" style={{ background: groupPalette(g.id, i).color }} />{g.title}
            </button>
          ))}
        </nav>
      )}

      {sections.map((sec, idx) => {
        const pal = groupPalette(sec.id, idx)
        return (
          <section key={sec.id} className="cy-sec" aria-label={sec.title}>
            <div className="cy-sec-h">
              <div className="cy-sec-title">
                <span className="cy-sec-dot" style={{ background: pal.color, boxShadow: '0 2px 0 ' + pal.shade }} aria-hidden />
                <h2>{sec.title}</h2>
              </div>
              <span className="muted small">{sec.decks.length} หมวด</span>
            </div>
            <div className="grid-games cy-grid">
              {sec.decks.map(d => (
                <button key={d.id} type="button" className="game-card" onClick={() => setOpen(d)}>
                  <div className="gc-top">
                    <span className="ic-tile" style={tileStyle(pal)}><Icon name={KIND_ICON[d.kind]} size={22} /></span>
                    <span className="tag">{countFor(d, 'all')} คำ</span>
                  </div>
                  <div><b>{d.title}</b><p>{KIND_TH[d.kind]}</p></div>
                </button>
              ))}
            </div>
          </section>
        )
      })}

      {open && <DeckSheet deck={open} onClose={() => setOpen(null)} onStart={(time, pick) => { setPlay({ deck: open, time, pick }); setOpen(null) }} />}
      {play && <ChayenPlay key={play.deck.id + play.time + play.pick} deck={play.deck} time={play.time} pick={play.pick} onExit={() => setPlay(null)} />}
    </div>
  )
}
