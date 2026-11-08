'use client'
import { useState } from 'react'
import Link from 'next/link'
import { Icon } from './Icon'
import { SetupSheet } from './SetupSheet'
import { CATS, GAMES } from '@/lib/games'
import type { Category, GameDef } from '@/lib/types'
import { useBest } from '@/lib/store'

export function GameCard({ g, onOpen, best }: { g: GameDef; onOpen: (g: GameDef) => void; best?: number }) {
  const c = CATS[g.category]
  const soon = g.status === 'soon'
  return (
    <button type="button" className={'game-card' + (soon ? ' soon' : '')} disabled={soon} onClick={() => onOpen(g)} aria-label={g.title + (soon ? ' เร็วๆ นี้' : '')}>
      <div className="gc-top">
        <span className="ic-tile" style={{ background: c.tint, color: c.color }}><Icon name={g.icon} size={22} /></span>
        {soon ? <span className="tag">เร็วๆ นี้</span> : best != null ? <span className="tag best">สูงสุด {best}</span> : null}
      </div>
      <div>
        <b>{g.title}</b>
        <p>{soon ? g.soonReason : g.tagline}</p>
      </div>
    </button>
  )
}

export function GamesBrowser({ category }: { category?: Category }) {
  const [open, setOpen] = useState<GameDef | null>(null)
  const [best] = useBest()
  const list = category ? GAMES.filter(g => g.category === category) : GAMES
  const live = list.filter(g => g.status === 'live')
  const soon = list.filter(g => g.status === 'soon')
  const cat = category ? CATS[category] : null
  return (
    <div>
      <div className="page-head">
        {cat ? (
          <>
            <span className="ic-tile" style={{ background: cat.tint, color: cat.color }}><Icon name={cat.icon} size={24} /></span>
            <div><h1 className="h2">{cat.title}</h1><p className="muted">{cat.blurb}</p></div>
          </>
        ) : (
          <div><h1 className="h2">เกมทั้งหมด</h1><p className="muted">{live.length} เกมพร้อมเล่น · อีก {soon.length} เกมกำลังเตรียมข้อมูล</p></div>
        )}
      </div>
      <nav className="seg" aria-label="หมวดเกม">
        <Link href="/games" aria-current={!category ? 'page' : undefined}>ทั้งหมด</Link>
        {(Object.keys(CATS) as Category[]).map(k => (
          <Link key={k} href={'/games/' + k} aria-current={category === k ? 'page' : undefined}>
            <Icon name={CATS[k].icon} size={15} />{CATS[k].title}
          </Link>
        ))}
      </nav>
      <div className="stack" style={{ gap: 28 }}>
        <div className="grid-games">{live.map(g => <GameCard key={g.id} g={g} onOpen={setOpen} best={best[g.id]} />)}</div>
        {soon.length > 0 && (
          <section>
            <div className="sec-h"><h2 className="h3">เร็วๆ นี้</h2></div>
            <div className="grid-games">{soon.map(g => <GameCard key={g.id} g={g} onOpen={setOpen} />)}</div>
          </section>
        )}
      </div>
      {open && <SetupSheet game={open} onClose={() => setOpen(null)} />}
    </div>
  )
}
