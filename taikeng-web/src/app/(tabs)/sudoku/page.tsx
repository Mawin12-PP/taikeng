'use client'
import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Icon } from '@/components/Icon'
import { useStore } from '@/lib/store'
import type { Kind } from '@/lib/sudoku/core'
import type { Level } from '@/lib/sudoku/gen'
import { START, POOL, KIND_TH, LEVEL_TH, keyOf, todayBkk, mmss, lastDay, type Ref } from '@/lib/sudoku/catalog'
import { loadAll, streak, playedDays, type SaveAll } from '@/lib/sudoku/save'
import '@/components/sudoku/sudoku.css'

const KINDS: Kind[] = ['9', '16', 'samurai']
const href = (r: Ref) => '/sudoku/play?k=' + encodeURIComponent(keyOf(r))
const levelsOf = (k: Kind): Level[] => (k === '9' ? ['e', 'm', 'h'] : ['m'])
const shift = (month: string, n: number) => { const d = new Date(month + '-01T00:00:00Z'); d.setUTCMonth(d.getUTCMonth() + n); return d.toISOString().slice(0, 7) }
const monthTh = (month: string) => new Date(month + '-01T00:00:00Z').toLocaleDateString('th-TH', { month: 'long', year: 'numeric', timeZone: 'UTC' })

export default function SudokuHub() {
  const [tab, setTab] = useStore<string>('tk.sudoku.tab', '9')
  const kind = (KINDS.includes(tab as Kind) ? tab : '9') as Kind
  const [save, setSave] = useState<SaveAll | null>(null)
  const [today, setToday] = useState('')
  const [month, setMonth] = useState('')
  const [picked, setPicked] = useState<string | null>(null)
  useEffect(() => { const t = todayBkk(); setToday(t); setMonth(t.slice(0, 7)); setSave(loadAll()) }, [])
  if (!save || !today) return <main className="page wrap"><div className="spinner" /></main>

  const status = (r: Ref) => {
    const k = keyOf(r), done = save.results[k], on = save.playing[k]
    return done ? `เสร็จแล้ว ${mmss(done.seconds)}` : on ? `กำลังเล่น ${mmss(on.elapsed)}` : 'ยังไม่เล่น'
  }
  const played = playedDays(save.results)
  const first = new Date(month + '-01T00:00:00Z')
  const daysIn = new Date(Date.UTC(first.getUTCFullYear(), first.getUTCMonth() + 1, 0)).getUTCDate()
  const nextFree = (level: Level): Ref => {
    let i = 0
    while (i < POOL[kind] - 1 && save.results[keyOf({ daily: false, kind, level, index: i })]) i++
    return { daily: false, kind, level, index: i }
  }
  const lastAvail = today < lastDay() ? today : lastDay()

  return (
    <main className="page wrap sd-hub">
      <div className="sd-head">
        <h1 style={{ margin: 0 }}>Sudoku</h1>
        <span className="tag"><Icon name="flame" size={12} /> เล่นติดกัน {streak(save.results, today)} วัน</span>
      </div>
      <div className="sd-tabs" role="tablist">
        {KINDS.map(k => <button key={k} type="button" role="tab" aria-selected={k === kind} className={'btn ' + (k === kind ? '' : 'btn-sec')} onClick={() => { setTab(k); setPicked(null) }}>{KIND_TH[k]}</button>)}
      </div>

      <section className="sd-hub">
        <b>โจทย์วันนี้</b>
        <div className="sd-today">
          {levelsOf(kind).map(level => {
            const r: Ref = { daily: true, kind, date: today, level }
            return (
              <Link key={level} href={href(r)} className={'sd-day' + (save.results[keyOf(r)] ? ' done' : '')}>
                <b>{kind === '9' ? LEVEL_TH[level] : KIND_TH[kind]}</b>
                <small>{status(r)}</small>
              </Link>
            )
          })}
        </div>
      </section>

      <section className="card sd-hub">
        <div className="sd-head">
          <button type="button" className="icon-btn" aria-label="เดือนก่อน" disabled={month <= START.slice(0, 7)} onClick={() => setMonth(shift(month, -1))}><Icon name="back" /></button>
          <b>{monthTh(month)}</b>
          <button type="button" className="icon-btn" aria-label="เดือนถัดไป" disabled={month >= today.slice(0, 7)} onClick={() => setMonth(shift(month, 1))}><Icon name="next" /></button>
        </div>
        <div className="sd-cal">
          {['อา', 'จ', 'อ', 'พ', 'พฤ', 'ศ', 'ส'].map(d => <span key={d}>{d}</span>)}
          {Array.from({ length: first.getUTCDay() }, (_, i) => <i key={'x' + i} />)}
          {Array.from({ length: daysIn }, (_, i) => {
            const d = `${month}-${String(i + 1).padStart(2, '0')}`
            return <button key={d} type="button" disabled={d < START || d > lastAvail} className={(played.has(d) ? 'played ' : '') + (d === today ? 'today' : '')} onClick={() => setPicked(d)}>{i + 1}</button>
          })}
        </div>
        {picked && (
          <div className="sd-today">
            {levelsOf(kind).map(level => {
              const r: Ref = { daily: true, kind, date: picked, level }
              return (
                <Link key={level} href={href(r)} className={'sd-day' + (save.results[keyOf(r)] ? ' done' : '')}>
                  <b>{new Date(picked + 'T00:00:00Z').toLocaleDateString('th-TH', { day: 'numeric', month: 'short', timeZone: 'UTC' })}{kind === '9' ? ' · ' + LEVEL_TH[level] : ''}</b>
                  <small>{status(r)}</small>
                </Link>
              )
            })}
          </div>
        )}
      </section>

      <section className="sd-hub">
        <b>เล่นไม่จำกัด</b>
        <div className="sd-today">
          {levelsOf(kind).map(level => (
            <Link key={level} href={href(nextFree(level))} className="sd-day">
              <b><Icon name="shuffle" size={14} /> {kind === '9' ? LEVEL_TH[level] : 'โจทย์ใหม่'}</b>
              <small>ไม่ได้เหรียญ</small>
            </Link>
          ))}
        </div>
      </section>
    </main>
  )
}
