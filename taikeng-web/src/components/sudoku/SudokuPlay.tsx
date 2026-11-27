'use client'
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import Link from 'next/link'
import { Icon } from '@/components/Icon'
import { useVisualViewport } from '@/components/play/Runner'
import { useWallet, walletChanged } from '@/lib/store'
import { geometry, parse, format, symbol, fromSymbol, conflicts, type Geometry } from '@/lib/sudoku/core'
import { solution as solveLogic } from '@/lib/sudoku/gen'
import { newPlay, reduce, digitDone, revealTarget, wrongCells, type Action, type PlayState } from '@/lib/sudoku/play'
import { fetchPuzzle, keyOf, dailyAvailable, todayBkk, HELP_COST, KIND_TH, LEVEL_TH, mmss, shareText, type HelpKind, type Ref } from '@/lib/sudoku/catalog'
import { loadAll, saveAll, streak, type Result } from '@/lib/sudoku/save'
import './sudoku.css'

const HELP_TH: Record<HelpKind, string> = { check: 'ตรวจช่องผิด', reveal: 'เฉลย 1 ช่อง' }
const MIN_CELL = 32 // px: smaller cells are hard to tap, so 16x16 offers zoom and samurai focuses one grid

type Loaded = { g: Geometry; sol: Int8Array; ref: Ref }

export function SudokuPlay({ refFromUrl }: { refFromUrl: Ref | null }) {
  useVisualViewport()
  const [loaded, setLoaded] = useState<Loaded | null | 'missing'>(null)
  const [s, setS] = useState<PlayState | null>(null)
  const token = useRef<string | undefined>(undefined)

  useEffect(() => {
    const r = refFromUrl
    if (!r || (r.daily && !dailyAvailable(r.date, todayBkk()))) { setLoaded('missing'); return }
    let off = false
    fetchPuzzle(r).then(p => {
      if (off) return
      const g = geometry(r.kind)
      const sol = p && solveLogic(g, parse(g, p))
      if (!p || !sol) { setLoaded('missing'); return }
      const key = keyOf(r)
      const saved = loadAll().playing[key]
      token.current = saved?.token
      setS(saved ? { ...saved, selected: null } : newPlay(key, g, p))
      setLoaded({ g, sol, ref: r })
      if (r.daily && !saved?.token) fetch('/api/sudoku/start', { method: 'POST', body: JSON.stringify({ key }) })
        .then(x => x.json()).then(j => { token.current = j.token }).catch(() => {})
    })
    return () => { off = true }
  }, [refFromUrl])

  if (loaded === 'missing') return (
    <div className="play-center">
      <Icon name="alert" size={32} />
      <b>ไม่พบโจทย์นี้</b>
      <Link className="btn" href="/sudoku">กลับหน้า Sudoku</Link>
    </div>
  )
  if (!loaded || !s) return <div className="play-center"><div className="spinner" /></div>
  return <Game {...loaded} s={s} setS={setS} token={token} />
}

function Game({ g, sol, ref, s, setS, token }: Loaded & { s: PlayState; setS: React.Dispatch<React.SetStateAction<PlayState | null>>; token: React.RefObject<string | undefined> }) {
  const act = useCallback((a: Action) => setS(x => (x ? reduce(g, sol, x, a) : x)), [g, sol, setS])
  const [wallet] = useWallet()
  const [ask, setAsk] = useState<HelpKind | null>(null)
  const [pending, setPending] = useState(false)
  const [msg, setMsg] = useState('')
  const [result, setResult] = useState<{ r: Result; claim: 'none' | 'pending' | 'ok' | 'error'; streak: number } | null>(null)

  // timer: only while visible and not finished
  useEffect(() => {
    if (s.done) return
    const t = setInterval(() => { if (document.visibilityState === 'visible') act({ t: 'tick', dt: 1 }) }, 1000)
    return () => clearInterval(t)
  }, [s.done, act])

  // save after changes (debounced) and when the page is hidden
  const latest = useRef(s)
  latest.current = s
  const save = useCallback(() => {
    const x = latest.current
    if (x.done) return
    const all = loadAll()
    all.playing[x.key] = { ...x, history: x.history.slice(-500), token: token.current }
    saveAll(all)
  }, [token])
  useEffect(() => { const t = setTimeout(save, 300); return () => clearTimeout(t) }, [s, save])
  useEffect(() => {
    const h = () => { if (document.visibilityState === 'hidden') save() }
    document.addEventListener('visibilitychange', h)
    return () => document.removeEventListener('visibilitychange', h)
  }, [save])

  // finish: store the result, then claim coins for a daily
  const finished = useRef(false)
  useEffect(() => {
    if (!s.done || finished.current) return
    finished.current = true
    const all = loadAll()
    const today = todayBkk()
    const r: Result = { key: s.key, finishedOn: today, seconds: s.elapsed, helps: s.helps, coins: 0 }
    all.results[s.key] ??= r
    delete all.playing[s.key]
    saveAll(all)
    const st = streak(all.results, today)
    if (!ref.daily) { setResult({ r, claim: 'none', streak: st }); return }
    setResult({ r, claim: 'pending', streak: st })
    fetch('/api/sudoku/claim', { method: 'POST', body: JSON.stringify({ token: token.current, grid: format(g, s.values) }) })
      .then(async x => {
        const j = await x.json()
        if (!x.ok) throw new Error(j.error)
        const a = loadAll(); if (a.results[s.key]) { a.results[s.key].coins = j.coins; saveAll(a) }
        walletChanged()
        setResult({ r: { ...r, coins: j.coins }, claim: 'ok', streak: st })
      })
      .catch(() => setResult({ r, claim: 'error', streak: st }))
  }, [s.done, s.key, s.elapsed, s.helps, s.values, ref, g, token])

  const applyHelp = async (k: HelpKind) => {
    setAsk(null)
    setPending(true)
    setMsg('')
    try {
      const x = await fetch('/api/sudoku/help', { method: 'POST', body: JSON.stringify({ kind: k }) })
      const j = await x.json().catch(() => ({}))
      if (x.status === 402) setMsg(`เหรียญไม่พอ ขาดอีก ${j.need ?? HELP_COST[k]} เหรียญ`)
      else if (!x.ok) setMsg('ใช้ตัวช่วยไม่ได้ตอนนี้')
      else {
        if (k === 'check') setS(x0 => (x0 ? reduce(g, sol, x0, { t: 'check', wrong: wrongCells(x0, sol) }) : x0))
        else setS(x0 => {
          const c = x0 && revealTarget(x0)
          return x0 && c != null ? reduce(g, sol, x0, { t: 'reveal', cell: c, v: sol[c] }) : x0
        })
        walletChanged()
      }
    } catch { setMsg('ใช้ตัวช่วยไม่ได้ตอนนี้') }
    setPending(false)
  }

  // keyboard (iPad keyboards and desktop)
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey) { if (e.key.toLowerCase() === 'z') { e.preventDefault(); act({ t: 'undo' }) } return }
      const k = e.key
      const v = fromSymbol(k, g.n)
      if (v) return act({ t: 'digit', v })
      if (k === 'Backspace' || k === 'Delete') return act({ t: 'erase' })
      if (k === 'n' || k === 'N') return act({ t: 'toggleNotes' })
      if (k === 'z' || k === 'Z') return act({ t: 'undo' })
      const d = ({ ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1] } as Record<string, number[]>)[k]
      if (!d) return
      e.preventDefault()
      setS(x => {
        if (!x) return x
        const [r, c] = x.selected == null ? [0, 0] : g.pos[x.selected]
        for (let i = 1; i < g.width; i++) {
          const nr = r + d[0] * i, nc = c + d[1] * i
          const cell = g.pos.findIndex(([a, b]) => a === nr && b === nc)
          if (cell >= 0) return { ...x, selected: cell }
          if (nr < 0 || nc < 0 || nr >= g.width || nc >= g.width) break
        }
        return x
      })
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [act, g, setS])

  const title = KIND_TH[ref.kind] + (ref.kind === '9' ? ' · ' + LEVEL_TH[ref.level] : '')
  const coins = wallet.balance
  return (
    <div className={'sd-wrap k' + g.n}>
      <header className="sd-top">
        <Link href="/sudoku" className="icon-btn" aria-label="ออก"><Icon name="x" /></Link>
        <b>{title}</b>
        <span className="sd-meta"><Icon name="clock" size={14} />{mmss(s.elapsed)}</span>
        <span className="sd-meta"><Icon name="coins" size={14} />{coins}</span>
      </header>
      <BoardArea g={g} s={s} act={act} />
      <div className="sd-msg" role="status">{s.wrongFull ? 'ยังมีช่องที่ผิด' : msg}</div>
      <div className="sd-tools">
        <button type="button" className="sd-tool" onPointerDown={() => act({ t: 'undo' })} disabled={!s.history.length}><Icon name="undo" /><span>ย้อน</span></button>
        <button type="button" className="sd-tool" onPointerDown={() => act({ t: 'erase' })}><Icon name="delete" /><span>ลบ</span></button>
        <button type="button" className={'sd-tool' + (s.noteMode ? ' on' : '')} onPointerDown={() => act({ t: 'toggleNotes' })} aria-pressed={s.noteMode}><Icon name="brush" /><span>โน้ต {s.noteMode ? 'เปิด' : 'ปิด'}</span></button>
        {(['check', 'reveal'] as const).map(k => {
          const poor = coins < HELP_COST[k]
          return (
            <button key={k} type="button" className="sd-tool" disabled={pending || poor} onClick={() => setAsk(k)}>
              <Icon name={poor ? 'lock' : k === 'check' ? 'search' : 'bulb'} />
              <span>{k === 'check' ? 'ตรวจ' : 'เฉลย'} {HELP_COST[k]}</span>
            </button>
          )
        })}
      </div>
      <div className="sd-keys">
        {Array.from({ length: g.n }, (_, i) => i + 1).map(v => (
          <button key={v} type="button" className={'sd-key' + (digitDone(sol, s, v) ? ' done' : '') + (s.noteMode ? ' note' : '')} onPointerDown={e => { e.preventDefault(); act({ t: 'digit', v }) }}>{symbol(v)}</button>
        ))}
      </div>
      {ask && (
        <div className="sd-sheet" onClick={() => setAsk(null)}>
          <div className="card" onClick={e => e.stopPropagation()}>
            <b>ใช้{HELP_TH[ask]} {HELP_COST[ask]} เหรียญ</b>
            <p>มีอยู่ {coins} เหรียญ</p>
            <div className="sd-row">
              <button type="button" className="btn btn-sec" onClick={() => setAsk(null)}>ยกเลิก</button>
              <button type="button" className="btn" disabled={pending} onClick={() => applyHelp(ask)}>ใช้เลย</button>
            </div>
          </div>
        </div>
      )}
      {result && <ResultCard r={ref} result={result.r} claim={result.claim} streak={result.streak} />}
    </div>
  )
}

function BoardArea({ g, s, act }: { g: Geometry; s: PlayState; act: (a: Action) => void }) {
  const area = useRef<HTMLDivElement>(null)
  const [cellPx, setCellPx] = useState(99)
  const [zoom, setZoom] = useState(false)
  const [focus, setFocus] = useState<number | null>(null)
  useLayoutEffect(() => {
    const el = area.current
    if (!el) return
    const ro = new ResizeObserver(() => setCellPx(Math.min(el.clientWidth, el.clientHeight) / g.width))
    ro.observe(el)
    return () => ro.disconnect()
  }, [g.width])
  const small = cellPx < MIN_CELL
  const sub = g.kind === 'samurai' && small ? focus : null

  // the cells on screen and where they sit
  const view = useMemo(() => {
    if (sub == null) return { cells: g.pos.map((_, i) => i), w: g.width, at: (c: number) => g.pos[c] }
    const list = g.subgrids[sub], idx = new Map(list.map((c, k) => [c, k]))
    return { cells: list, w: 9, at: (c: number) => { const k = idx.get(c)!; return [Math.floor(k / 9), k % 9] as [number, number] } }
  }, [g, sub])

  const hl = useMemo(() => {
    const unit = new Set<number>(), same = new Set<number>()
    const c = s.selected
    if (c != null) {
      for (const u of g.cellUnits[c]) for (const x of g.units[u]) unit.add(x)
      const v = s.values[c]
      if (v) s.values.forEach((y, i) => { if (y === v) same.add(i) })
    }
    return { unit, same, bad: conflicts(g, s.values), marked: new Set(s.marked) }
  }, [g, s.selected, s.values, s.marked])

  const selectedEl = useRef<HTMLButtonElement | null>(null)
  useEffect(() => { if (zoom) selectedEl.current?.scrollIntoView({ block: 'nearest', inline: 'nearest' }) }, [zoom, s.selected])

  const tap = (c: number) => {
    if (g.kind === 'samurai' && small && sub == null) {
      // focus the grid the cell belongs to (the outer one for shared corners)
      const i = g.subgrids.findIndex((l, k) => k !== 2 && l.includes(c))
      setFocus(i < 0 ? 2 : i)
    }
    act({ t: 'select', cell: c })
  }

  const has = new Set(view.cells.map(c => view.at(c).join()))
  const selV = s.selected != null ? s.values[s.selected] : 0
  return (
    <div className="sd-area" ref={area}>
      <div className={'sd-scroll' + (zoom && small && g.kind === '16' ? ' zoomed' : '')}>
        <div className="sd-board" style={{ gridTemplateColumns: `repeat(${view.w}, 1fr)`, ['--w' as any]: view.w }}>
          {view.cells.map(c => {
            const [r, col] = view.at(c)
            const box = g.box
            const cls = ['sd-cell']
            if ((col + 1) % box === 0) cls.push('br')
            if ((r + 1) % box === 0) cls.push('bb')
            if (!has.has(`${r},${col - 1}`)) cls.push('bl')
            if (!has.has(`${r - 1},${col}`)) cls.push('bt')
            if (c === s.selected) cls.push('sel')
            else if (hl.same.has(c)) cls.push('same')
            else if (hl.unit.has(c)) cls.push('unit')
            if (s.given[c]) cls.push('given')
            else if (s.revealed[c]) cls.push('revealed')
            if (hl.bad.has(c) || hl.marked.has(c)) cls.push('bad')
            const v = s.values[c]
            return (
              <button key={c} type="button" ref={c === s.selected ? selectedEl : undefined} className={cls.join(' ')} style={{ gridRow: r + 1, gridColumn: col + 1 }} onPointerDown={e => { e.preventDefault(); tap(c) }} aria-label={`แถว ${r + 1} คอลัมน์ ${col + 1}${v ? ' ' + symbol(v) : ''}`}>
                {v ? symbol(v) : s.notes[c] ? (
                  <span className="sd-notes" style={{ ['--b' as any]: g.box }}>
                    {Array.from({ length: g.n }, (_, i) => <i key={i} className={selV === i + 1 ? 'hit' : ''}>{s.notes[c] & (1 << i) ? symbol(i + 1) : ''}</i>)}
                  </span>
                ) : null}
              </button>
            )
          })}
        </div>
      </div>
      {g.kind === '16' && small && (
        <button type="button" className="sd-zoom icon-btn" onClick={() => setZoom(z => !z)} aria-pressed={zoom} aria-label="ซูม"><Icon name="zoom-in" /></button>
      )}
      {g.kind === 'samurai' && small && (
        <div className="sd-mini" aria-label="เลือกกระดานย่อย">
          {[0, 1, 2, 3, 4].map(i => <button key={i} type="button" className={'m' + i + (sub === i ? ' on' : '')} onClick={() => setFocus(i)} aria-label={'กระดาน ' + (i + 1)} />)}
          <button type="button" className={'all' + (sub == null ? ' on' : '')} onClick={() => setFocus(null)}>ทั้งหมด</button>
        </div>
      )}
    </div>
  )
}

function ResultCard({ r, result, claim, streak: st }: { r: Ref; result: Result; claim: 'none' | 'pending' | 'ok' | 'error'; streak: number }) {
  const [copied, setCopied] = useState(false)
  const share = async () => {
    const text = shareText(r, result.seconds, result.helps) + '\n' + location.href
    try {
      if (navigator.share) await navigator.share({ text })
      else { await navigator.clipboard.writeText(text); setCopied(true) }
    } catch {}
  }
  const used = result.helps.check + result.helps.reveal
  return (
    <div className="sd-sheet">
      <div className="card sd-result">
        <Icon name="check" size={28} />
        <b>เสร็จแล้ว</b>
        <p>{KIND_TH[r.kind]}{r.kind === '9' ? ' ' + LEVEL_TH[r.level] : ''} · {mmss(result.seconds)} · {used ? `ใช้ตัวช่วย ${used} ครั้ง` : 'ไม่ใช้ตัวช่วย'}</p>
        {claim === 'pending' && <p>กำลังรับเหรียญ...</p>}
        {claim === 'ok' && <p><Icon name="coins" size={14} /> ได้ {result.coins} เหรียญ</p>}
        {claim === 'error' && <p>รับเหรียญไม่ได้ตอนนี้</p>}
        {r.daily && <p><Icon name="flame" size={14} /> เล่นติดกัน {st} วัน</p>}
        <div className="sd-row">
          <button type="button" className="btn btn-sec" onClick={share}>{copied ? 'คัดลอกแล้ว' : 'แชร์ผล'}</button>
          <Link className="btn" href="/sudoku">กลับหน้า Sudoku</Link>
        </div>
      </div>
    </div>
  )
}
