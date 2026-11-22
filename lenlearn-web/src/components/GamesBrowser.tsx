'use client'
import { useState, type CSSProperties } from 'react'
import Link from 'next/link'
import { Icon } from './Icon'
import { SetupSheet } from './SetupSheet'
import { CHEER, Drips, Sparkle, tileStyle } from './Deco'
import { CATS, GAMES, OPEN_CATS, gameById } from '@/lib/games'
import type { Category, GameDef } from '@/lib/types'
import { useBest, useRecents, useStats } from '@/lib/store'

export function GameCard({ g, onOpen, best }: { g: GameDef; onOpen: (g: GameDef) => void; best?: number }) {
  const c = CATS[g.category]
  const soon = g.status === 'soon'
  return (
    <button type="button" className={'game-card' + (soon ? ' soon' : '')} disabled={soon} onClick={() => onOpen(g)} aria-label={g.title + (soon ? ' เร็วๆ นี้' : '')}>
      <div className="gc-top">
        <span className="ic-tile" style={soon ? { background: 'transparent', color: '#9A8A66', border: '2px dashed #D9C69A' } : tileStyle(c)}><Icon name={g.icon} size={24} /></span>
        {soon ? <span className="tag">เร็วๆ นี้</span> : best != null ? <span className="tag best">สูงสุด {best}</span> : null}
      </div>
      <div>
        <b>{g.title}</b>
        <p>{soon ? g.soonReason : g.tagline}</p>
      </div>
    </button>
  )
}

/** Fills the rest of a category's last row with a tile in that category's colors. */
function Filler({ k }: { k: Category }) {
  const c = CATS[k]
  const vars = { '--c': c.color, '--t': c.tint, '--d': c.color + '33', '--s': c.shade } as CSSProperties
  return (
    <div className="ll-filler" aria-hidden style={vars}>
      <span className="ic-tile" style={tileStyle(c)}><Icon name={c.icon} size={40} /></span>
      <span className="txt">{CHEER[k]}</span>
      <Sparkle size={24} color={c.color} style={{ right: 18, top: 14 }} />
      <Sparkle size={16} color={c.color} delay={1} style={{ left: 22, bottom: 16 }} />
    </div>
  )
}

export function GamesBrowser({ category }: { category?: Category }) {
  const [open, setOpen] = useState<GameDef | null>(null)
  const [best] = useBest()
  const [recents] = useRecents()
  const [st] = useStats()
  const list = category ? GAMES.filter(g => g.category === category) : GAMES
  const live = list.filter(g => g.status === 'live')
  const soon = list.filter(g => g.status === 'soon')
  const cat = category ? CATS[category] : null

  // progress across every live game: a game counts once it has a play or a best score on this device
  const allLive = GAMES.filter(g => g.status === 'live')
  const played = allLive.filter(g => (st.byGame[g.id] ?? 0) > 0 || best[g.id] != null).length
  const last = recents.map(r => gameById(r.game)).find((g): g is GameDef => !!g && g.status === 'live')
  const pickRandom = () => { if (allLive.length) setOpen(allLive[Math.floor(Math.random() * allLive.length)]) }
  const sections = (category ? [category] : OPEN_CATS).filter(k => live.some(g => g.category === k))

  return (
    <div>
      <div className="ll-head">
        <div className="page-head" style={{ marginBottom: 0 }}>
          {cat ? (
            <>
              <span className="ic-tile" style={{ ...tileStyle(cat), width: 56, height: 56 }}><Icon name={cat.icon} size={28} /></span>
              <div><h1 className="h2">{cat.title}</h1><p className="muted">{cat.blurb}</p></div>
            </>
          ) : (
            <div><h1 className="h1">เกมทั้งหมด</h1><p className="muted">{live.length} เกมพร้อมเล่น · อีก {soon.length} เกมกำลังเตรียมข้อมูล</p></div>
          )}
        </div>
        {!category && (
          <div className="ll-progress">
            <div className="ll-progress-top"><span>เล่นแล้ว <b style={{ color: 'var(--ok)' }}>{played}</b>/{allLive.length} เกม</span><Icon name="trophy" size={26} /></div>
            <div className="ll-bar" role="progressbar" aria-valuemin={0} aria-valuemax={allLive.length} aria-valuenow={played} aria-label={'เล่นแล้ว ' + played + ' จาก ' + allLive.length + ' เกม'}>
              <i style={{ width: (allLive.length ? (played / allLive.length) * 100 : 0) + '%' }} />
            </div>
          </div>
        )}
      </div>

      {!category && (
        <section className="ll-heroes" aria-label="เล่นต่อ">
          {last ? (
            <button type="button" className="ll-hero" onClick={() => setOpen(last)}>
              <span className="ll-hero-clip" />
              <Drips color="#2E8540" shade="#1E6230" />
              <span className="ll-hero-art" aria-hidden>
                <span style={{ color: CATS[last.category].shade }}><Icon name={last.icon} size={54} /></span>
                <Sparkle size={26} style={{ left: -26, top: -6 }} />
                <Sparkle size={18} delay={1} style={{ right: -22, top: 14 }} />
                <Sparkle size={22} color="#F5B700" delay={2} style={{ left: -12, bottom: -18 }} />
              </span>
              <span className="ll-hero-badge">เล่นต่อจากครั้งก่อน{best[last.id] != null ? ' · สูงสุด ' + best[last.id] : ''}</span>
              <span className="ll-hero-title">{last.title}</span>
              <span className="ll-hero-sub">{last.tagline}</span>
              <span className="btn">เล่นเลย</span>
            </button>
          ) : null}
          <button type="button" className="ll-rand" onClick={pickRandom}>
            <Drips color="#F25C2A" shade="#C2401A" />
            <span className="ll-dice" aria-hidden><Icon name="dice" size={52} /></span>
            <Sparkle size={22} style={{ right: 26, top: 16 }} />
            <Sparkle size={16} color="#F5B700" delay={2} style={{ right: 118, top: 26 }} />
            <span><b>สุ่มเกมให้หน่อย</b><span>เลือกไม่ถูก ให้ลูกเต๋าเลือกแทน</span></span>
          </button>
        </section>
      )}

      <nav className="seg" aria-label="หมวดเกม">
        <Link href="/games" aria-current={!category ? 'page' : undefined}><span className="ll-dot" style={{ background: '#D9C69A' }} />ทั้งหมด</Link>
        {OPEN_CATS.map(k => (
          <Link key={k} href={'/games/' + k} aria-current={category === k ? 'page' : undefined}>
            <span className="ll-dot" style={{ background: CATS[k].color }} />{CATS[k].title}
          </Link>
        ))}
      </nav>

      {sections.map(k => {
        const c = CATS[k]
        const games = live.filter(g => g.category === k)
        return (
          <section key={k} className="ll-sec" aria-label={c.title}>
            {!category && (
              <div className="ll-sec-h">
                <span className="ic-tile" style={tileStyle(c)}><Icon name={c.icon} size={22} /></span>
                <div><h2>{c.title}</h2><p>{c.blurb}</p></div>
              </div>
            )}
            <div className="grid-games">
              {games.map(g => <GameCard key={g.id} g={g} onOpen={setOpen} best={best[g.id]} />)}
              <Filler k={k} />
            </div>
          </section>
        )
      })}

      {soon.length > 0 && (
        <section className="ll-sec">
          <div className="sec-h"><h2 className="h3">เร็วๆ นี้</h2></div>
          <div className="grid-games">{soon.map(g => <GameCard key={g.id} g={g} onOpen={setOpen} />)}</div>
        </section>
      )}
      {open && <SetupSheet game={open} onClose={() => setOpen(null)} />}
    </div>
  )
}
