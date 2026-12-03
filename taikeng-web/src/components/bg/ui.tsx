'use client'
// Shared building blocks for the board game screens and phones.
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { Icon } from '../Icon'
import type { P } from '@/lib/bg/types'

export type UiCtx = {
  players: P[]
  /** host clock offset: hostNow = Date.now() + offset */
  offset: number
  myId: string
  online: Set<string>
  room?: string
}
export const Ui = createContext<UiCtx>({ players: [], offset: 0, myId: '', online: new Set() })
export const useUi = () => useContext(Ui)
export const useName = () => {
  const { players } = useUi()
  return (id: string | null | undefined) => (id ? players.find(p => p.id === id)?.name ?? '?' : '-')
}

export type ScreenProps = { g: any; host: (a: any) => void }
export type PhoneProps = { g: any; me: any; act: (a: any) => void }

/** host-synced clock, re-rendering every 250 ms */
export function useNow() {
  const { offset } = useUi()
  const [, set] = useState(0)
  useEffect(() => {
    const t = setInterval(() => set(x => x + 1), 250)
    return () => clearInterval(t)
  }, [])
  return Date.now() + offset
}

export function Countdown({ until, big }: { until?: number | null; big?: boolean }) {
  const now = useNow()
  if (!until) return null
  const s = Math.max(0, Math.ceil((until - now) / 1000))
  return (
    <span className={'bg-timer' + (big ? ' big' : '') + (s <= 10 ? ' low' : '')}>
      <Icon name="timer" size={big ? 28 : 16} />
      <b className="mono">{Math.floor(s / 60)}:{String(s % 60).padStart(2, '0')}</b>
    </span>
  )
}

/** secret content that shows only while pressed, so people next to you can't read it */
export function Hold({ children, label = 'กดค้างเพื่อดู' }: { children: ReactNode; label?: string }) {
  const [on, setOn] = useState(false)
  return (
    <button
      type="button"
      className={'bg-hold' + (on ? ' on' : '')}
      onPointerDown={() => setOn(true)}
      onPointerUp={() => setOn(false)}
      onPointerLeave={() => setOn(false)}
      onPointerCancel={() => setOn(false)}
      onContextMenu={e => e.preventDefault()}
    >
      {on ? <div className="bg-hold-in">{children}</div> : <span className="bg-hold-cover"><Icon name="lock" size={20} />{label}</span>}
    </button>
  )
}

/** list of players to tap one */
export function PickPlayer({ ids, onPick, picked, disabled, note }: { ids: string[]; onPick: (id: string) => void; picked?: string | null | string[]; disabled?: boolean; note?: (id: string) => ReactNode }) {
  const name = useName()
  const sel = (id: string) => (Array.isArray(picked) ? picked.includes(id) : picked === id)
  return (
    <div className="bg-pick">
      {ids.map(id => (
        <button key={id} type="button" className="chip" aria-pressed={sel(id)} disabled={disabled} onClick={() => onPick(id)}>
          {name(id)}{note?.(id)}
        </button>
      ))}
    </div>
  )
}

export function Chip({ id, tone, children }: { id: string; tone?: 'ok' | 'bad' | 'gold' | 'ink' | 'dim'; children?: ReactNode }) {
  const name = useName()
  const { online } = useUi()
  return (
    <span className={'bg-chip' + (tone ? ' ' + tone : '') + (online.has(id) ? '' : ' off')}>
      {name(id)}{children}
    </span>
  )
}

export function Wait({ text }: { text: ReactNode }) {
  return <div className="bg-wait"><div className="spinner" /><p className="muted">{text}</p></div>
}

export function Section({ title, children, right }: { title?: ReactNode; children: ReactNode; right?: ReactNode }) {
  return (
    <section className="bg-sec">
      {(title || right) && <div className="bg-sec-h">{title && <b>{title}</b>}{right}</div>}
      {children}
    </section>
  )
}

export function Log({ lines }: { lines: string[] }) {
  if (!lines?.length) return null
  return <ol className="bg-log">{lines.slice(-6).map((l, i) => <li key={i}>{l}</li>)}</ol>
}

export type Tone = 'r' | 'b' | 'ink' | 'gold' | 'ok' | 'bad' | 'accent' | 'plain'

/** big phase banner on the shared screen: who is up and what to do now */
export function Banner({ tone = 'ink', kicker, title, sub, right }: { tone?: Tone; kicker?: ReactNode; title: ReactNode; sub?: ReactNode; right?: ReactNode }) {
  return (
    <div className={'bg-banner t-' + tone}>
      <div className="bg-banner-txt">
        {kicker && <span className="bg-banner-k">{kicker}</span>}
        <b className="bg-banner-t">{title}</b>
        {sub && <span className="bg-banner-s">{sub}</span>}
      </div>
      {right && <div className="bg-banner-r">{right}</div>}
    </div>
  )
}

/** phone view for games that are played on the shared screen */
export function LookUp({ title = 'ดูที่จอกลาง', text, children }: { title?: ReactNode; text?: ReactNode; children?: ReactNode }) {
  return (
    <div className="bg-lookup">
      <span className="bg-lookup-ic"><Icon name="tv" size={34} /></span>
      <b className="h2">{title}</b>
      {text && <p className="muted">{text}</p>}
      {children}
    </div>
  )
}
