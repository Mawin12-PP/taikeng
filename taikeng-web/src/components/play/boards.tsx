'use client'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { SearchInput } from './inputs'
import { pack, packObj } from '@/lib/data'
import { getVolume } from '@/lib/audio'
import { bfs } from '@/lib/games-extra'
import type { MetroStation, Option, Stage, WordleRow } from '@/lib/types'
import { haversineKm, mulberry, shuffle } from '@/lib/util'

export type Finish = (ok: boolean, opts?: { points?: number; scale?: number; note?: string }) => void

/* ---------- wordle rows ---------- */
export function WordleGrid({ cols, rows, max }: { cols: string[]; rows: WordleRow[]; max: number }) {
  if (!rows.length) return null
  return (
    <div className="wordle" role="table" aria-label="ผลการทาย">
      <div className="wordle-h" role="row">{cols.map(c => <span key={c} role="columnheader">{c}</span>)}</div>
      {rows.map((r, i) => (
        <div key={i} className="wordle-r" role="row">
          <p className="wordle-t">{i + 1}. {r.title}</p>
          <div className="wordle-c">
            {r.cells.map(c => (
              <span key={c.k} className={'cell ' + c.s} role="cell" title={c.k}>
                <Icon name={c.s === 'g' ? 'check' : c.s === 'y' ? 'alert' : 'x'} size={12} />{c.v}
              </span>
            ))}
          </div>
        </div>
      ))}
      <p className="muted small">เขียว = ตรง · เหลือง = ใกล้เคียง · เทา = ไม่ตรง</p>
    </div>
  )
}

/* ---------- two answers (mashup) ---------- */
export function Search2Input({ options, placeholder, onSubmit }: { options: Option[]; placeholder?: string; onSubmit: (v: string) => void }) {
  const [sel, setSel] = useState<(Option | null)[]>([null, null])
  const [active, setActive] = useState(0)
  // after a pick, jump to the other song if it is still empty
  const set = (v: string) => {
    const o = options.find(x => x.value === v) ?? null
    setSel(s => { const n = s.slice(); n[active] = o; return n })
    setActive(a => (!sel[1 - a] ? 1 - a : a))
  }
  const ready = sel[0] && sel[1]
  const check = () => { if (sel[0] && sel[1]) onSubmit(JSON.stringify([sel[0].value, sel[1].value])) }
  return (
    <div className="search2">
      <div className="pick2">
        {[0, 1].map(i => (
          <button key={i} type="button" className={'pick' + (active === i ? ' on' : '')} onClick={() => setActive(i)}>
            <small>เพลงที่ {i + 1}{active !== i && <em className="kbd"> · Tab</em>}</small>
            <b>{sel[i]?.label ?? 'แตะแล้วพิมพ์ชื่อ'}</b>
            {sel[i]?.sub && <small>{sel[i]?.sub}</small>}
          </button>
        ))}
      </div>
      <SearchInput options={options} placeholder={placeholder} onSubmit={set} onTab={() => setActive(a => 1 - a)} onEmptyEnter={check} focusTrigger={active} />
      <button type="button" className="btn btn-pri" disabled={!ready} onClick={check}>ตรวจคำตอบ<em className="kbd">{ready ? ' (Enter)' : ''}</em></button>
    </div>
  )
}

/* ---------- picture reveal ---------- */
const OPEN_GAP_MS = 2500 // minimum wait between two manually opened jigsaw tiles
export function RevealStage({ src, mode, seed, progress, boost, onBad }: { src: string; mode: 'jigsaw' | 'unblur' | 'zoom'; seed: number; progress: number; boost?: boolean; onBad: () => void }) {
  const cols = 5, rowsN = 4
  const order = useMemo(() => shuffle(Array.from({ length: cols * rowsN }, (_, i) => i), mulberry(seed)), [seed])
  const [opened, setOpened] = useState<Set<number>>(new Set()) // jigsaw: tiles are uncovered only by the player, never by the clock
  const [cool, setCool] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  useEffect(() => () => { if (timer.current) clearTimeout(timer.current) }, [])
  const hidden = new Set(Array.from({ length: cols * rowsN }, (_, i) => i))
  for (const i of opened) hidden.delete(i)
  if (boost) for (const i of order.slice(0, 6)) hidden.delete(i) // the second hint opens six tiles
  const open = (i: number) => {
    if (cool || !hidden.has(i)) return
    setOpened(o => new Set(o).add(i))
    setCool(true)
    timer.current = setTimeout(() => setCool(false), OPEN_GAP_MS)
  }
  const openRef = useRef(open)
  openRef.current = open
  useEffect(() => {
    if (mode !== 'jigsaw') return
    const h = (e: KeyboardEvent) => {
      if (!e.altKey || e.code !== 'KeyO' || e.repeat) return
      e.preventDefault()
      const next = order.find(i => hidden.has(i)) // same order as the hint's tiles
      if (next != null) openRef.current(next)
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  })
  const p = Math.min(1, Math.max(0, progress))
  // zoom and blur finish early (about 60% of the time) and start gently, so the subject is readable long before the timer ends
  const e = 1 - Math.pow(1 - Math.min(1, p * 1.6), 2)
  // the box takes the picture's own shape so nothing is cut off; until it loads it stays 4:3
  const [ratio, setRatio] = useState<number | null>(null)
  return (
    <div className="reveal-box" aria-label="ภาพปริศนา" style={ratio ? { aspectRatio: String(ratio), width: 'min(100%, 520px, calc(46dvh * ' + ratio.toFixed(4) + '))' } : undefined}>
      <img
        src={src}
        alt=""
        referrerPolicy="no-referrer"
        onError={onBad}
        onLoad={e => { const i = e.currentTarget; if (i.naturalWidth && i.naturalHeight) setRatio(i.naturalWidth / i.naturalHeight) }}
        style={mode === 'unblur' ? { filter: 'blur(' + ((1 - e) * 18).toFixed(1) + 'px)', transform: 'scale(1.05)' } : mode === 'zoom' ? { transform: 'scale(' + (1 + (1 - e) * 1.6).toFixed(3) + ')', transformOrigin: '50% 50%' } : undefined}
      />
      {mode === 'jigsaw' && (
        <div className={'jig' + (cool ? ' cool' : '')} style={{ gridTemplateColumns: 'repeat(' + cols + ', 1fr)' }}>
          {Array.from({ length: cols * rowsN }, (_, i) => <i key={i} className={hidden.has(i) ? 'on' : ''} onClick={() => open(i)} />)}
        </div>
      )}
      <span className="reveal-tag">{mode === 'jigsaw' ? (cool ? 'รอสักครู่ก่อนเปิดช่องถัดไป' : 'จิ๊กซอว์ แตะช่องเพื่อเปิด') : mode === 'unblur' ? 'ภาพเบลอ' : 'ซูมถอยจากกลางภาพ'}{mode === 'jigsaw' && !cool && <em className="kbd"> · Alt+O</em>}</span>
    </div>
  )
}

/* ---------- Border Chain (provinces and countries) ---------- */
type Shape = { id: string; d: string; cx: number; cy: number }
type ChainMap = { w: number; h: number; shapes: Shape[] }
type Node = { id: string; label: string; sub: string; adj: string[] }
export function ChainBoard({ start, end, mode = 'province', names, hint, onFinish, done }: { start: string; end: string; mode?: 'province' | 'country'; names?: Record<string, string>; hint: number; onFinish: Finish; done: boolean }) {
  const world = mode === 'country'
  const [map, setMap] = useState<ChainMap | null>(null)
  const [failed, setFailed] = useState(false)
  const [nodes, setNodes] = useState<Node[]>([])
  const [chain, setChain] = useState<string[]>([start])
  const [links, setLinks] = useState<[string, string][]>([])
  const [wrong, setWrong] = useState(0)
  const [msg, setMsg] = useState<string | null>(null)
  const finished = useRef(false)
  useEffect(() => {
    if (world) {
      packObj<any>('world-countries').then(m => setMap({ w: m.w, h: m.h, shapes: m.countries })).catch(() => setFailed(true))
      pack('countries').then(cs => setNodes(cs.map((c: any) => ({ id: c.id, label: c.th, sub: c.en, adj: c.adj ?? [] }))))
    } else {
      packObj<any>('th-map').then(m => setMap({ w: m.w, h: m.h, shapes: m.provinces })).catch(() => setFailed(true))
      pack('provinces').then(ps => setNodes(ps.map((p: any) => ({ id: p.th, label: p.th, sub: p.en, adj: p.adj }))))
    }
  }, [world])
  const nm = useMemo(() => new Map(nodes.map(n => [n.id, n.label])), [nodes])
  const label = (id: string) => names?.[id] ?? nm.get(id) ?? id
  const adj = useMemo(() => {
    const ids = new Set(map?.shapes.map(s => s.id) ?? [])
    const m = new Map<string, string[]>()
    for (const n of nodes) if (ids.has(n.id)) m.set(n.id, [])
    for (const n of nodes) for (const a of n.adj) if (m.has(n.id) && m.has(a)) { m.get(n.id)!.push(a); if (!m.get(a)!.includes(n.id)) m.get(a)!.push(n.id) }
    return m
  }, [nodes, map])
  const shortest = useMemo(() => (adj.size ? bfs(adj, start, end).length - 1 : 0), [adj, start, end])
  const last = chain[chain.length - 1]
  const unit = world ? 'ประเทศ' : 'จังหวัด'
  const centroid = useMemo(() => new Map((map?.shapes ?? []).map(p => [p.id, p])), [map])
  // the chain is a growing group: a new place only has to touch ANY place already in it. From the group, the
  // member that is closest to the end (fewest steps) drives the hints.
  const anchor = useMemo(() => {
    if (!adj.size) return last
    let best = last, bd = 1e9
    for (const c of chain) { const p = bfs(adj, c, end); const d = p.length ? p.length - 1 : 1e9; if (d < bd || (d === bd && c === last)) { bd = d; best = c } }
    return best
  }, [adj, chain, end, last])
  const nextOnPath = useMemo(() => (adj.size ? bfs(adj, anchor, end)[1] ?? null : null), [adj, anchor, end])
  const options = useMemo<Option[]>(() => nodes.filter(n => adj.has(n.id) && !chain.includes(n.id) && n.id !== end).map(n => ({ value: n.id, label: n.label, sub: n.sub, aliases: [n.sub] })), [nodes, adj, chain, end])

  const attempt = useCallback((id: string) => {
    if (done || finished.current || !adj.size || !adj.has(id)) return
    if (chain.includes(id)) { setMsg(label(id) + ' อยู่ในเส้นทางแล้ว'); return }
    if (id === end) { setMsg('ไม่ต้องใส่ปลายทาง ใส่แค่พื้นที่ระหว่างทางจนต่อถึงปลายทาง'); return }
    const touching = chain.filter(c => (adj.get(c) ?? []).includes(id))
    if (!touching.length) {
      const w = wrong + 1
      setWrong(w)
      setMsg(label(id) + ' ไม่ติดกับพื้นที่ใดที่ต่อไว้แล้ว')
      return
    }
    const next = [...chain, id]
    setChain(next)
    setLinks(l => [...l, [touching[touching.length - 1], id]])
    setMsg(null)
    // the player only names the places in between: the chain is complete once a placed one borders the end
    const placed = next.length - 1, need = Math.max(0, shortest - 1)
    if ((adj.get(id) ?? []).includes(end)) {
      finished.current = true
      setChain([...next, end])
      setLinks(l => [...l, [id, end]])
      // any route is accepted; every place beyond the fewest costs 20% of the points (floor 40%)
      const extra = Math.max(0, placed - need)
      onFinish(true, { scale: Math.max(0.4, 1 - 0.2 * extra), note: 'ใช้ ' + placed + ' ' + unit + ' (น้อยที่สุด ' + need + ')' + (extra ? ' · อ้อม ' + extra + ' ' + unit + ' คะแนนลด' : '') })
      return
    }
    if (placed >= need + 4) { finished.current = true; onFinish(false, { note: 'อ้อมเยอะเกินไป' }) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [done, adj, chain, wrong, end, shortest, onFinish, nm])

  const dir = useMemo(() => {
    const a = centroid.get(anchor), b = centroid.get(end)
    if (!a || !b) return ''
    const ang = (Math.atan2(a.cy - b.cy, b.cx - a.cx) * 180) / Math.PI
    const dn = ['ทิศตะวันออก', 'ทิศตะวันออกเฉียงเหนือ', 'ทิศเหนือ', 'ทิศตะวันตกเฉียงเหนือ', 'ทิศตะวันตก', 'ทิศตะวันตกเฉียงใต้', 'ทิศใต้', 'ทิศตะวันออกเฉียงใต้']
    return dn[Math.round(((ang + 360) % 360) / 45) % 8]
  }, [centroid, anchor, end])

  const vb = useMemo(() => {
    if (!map) return '0 0 100 100'
    const pts = [...new Set([start, end, ...chain, ...(hint >= 2 && nextOnPath ? [nextOnPath] : [])])].map(n => centroid.get(n)).filter(Boolean) as { cx: number; cy: number }[]
    if (!pts.length) return '0 0 ' + map.w + ' ' + map.h
    const xs = pts.map(q => q.cx), ys = pts.map(q => q.cy)
    const spread = Math.max(Math.max(...xs) - Math.min(...xs), (Math.max(...ys) - Math.min(...ys)) * (world ? 2 : 1))
    const size = Math.max(world ? 700 : 420, spread + (world ? 420 : 240))
    const cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (Math.max(...ys) + Math.min(...ys)) / 2
    const w = size, h = world ? size / 2 : size
    return (cx - w / 2).toFixed(0) + ' ' + (cy - h / 2).toFixed(0) + ' ' + w.toFixed(0) + ' ' + h.toFixed(0)
  }, [map, centroid, start, end, chain, hint, nextOnPath, world])

  if (failed) return <p className="fb"><Icon name="alert" size={14} />โหลดแผนที่ไม่ได้ กดข้ามข้อนี้ได้เลย</p>
  if (!map) return <div className="board-load"><div className="spinner" /></div>
  const fs = world ? 22 : 20
  return (
    <div className="board">
      <svg viewBox={vb} className={'map-svg ' + (world ? 'chain-world' : 'thai')} role="img" aria-label={world ? 'แผนที่โลก' : 'แผนที่จังหวัดประเทศไทย'}>
        {world && <rect x="0" y="0" width={map.w} height={map.h} className="sea" />}
        {map.shapes.map(p => {
          const inChain = chain.includes(p.id)
          const cls = 'prov' + (world ? ' land-c' : '') + (p.id === start ? ' start' : '') + (p.id === end ? ' end' : '') + (inChain ? ' chain' : '') + (hint >= 2 && p.id === nextOnPath && !done ? ' next' : '')
          return <path key={p.id} d={p.d} className={cls} />
        })}
        {links.map(([from, to]) => {
          const a = centroid.get(from), b = centroid.get(to)
          return a && b ? <line key={to} x1={a.cx} y1={a.cy} x2={b.cx} y2={b.cy} className="link" style={world ? { strokeWidth: 9 } : undefined} /> : null
        })}
        {[...new Set([start, end, ...chain])].map(n => {
          const c = centroid.get(n)
          return c ? <text key={n} x={c.cx} y={c.cy} className={'lbl' + (n === end ? ' end' : '')} style={{ fontSize: fs }} textAnchor="middle">{label(n)}</text> : null
        })}
      </svg>
      <div className="board-info">
        <p className="chain-path" aria-live="polite">{chain.map(label).join(' → ')}</p>
        {hint >= 1 && !done && dir && <p className="hint-out"><Icon name="compass" size={14} />ปลายทาง {label(end)} อยู่{dir}ของ {label(anchor)}</p>}
        {hint >= 2 && !done && nextOnPath && <p className="hint-out"><Icon name="bulb" size={14} />ก้าวถัดไปที่สั้นที่สุดคือ {label(nextOnPath)}</p>}
        {msg && <p className="fb"><Icon name="alert" size={14} />{msg}</p>}
      </div>
      {!done && <SearchInput options={options} placeholder={'พิมพ์' + unit + 'ระหว่างทางที่ติดกับพื้นที่ที่ต่อไว้แล้ว'} onSubmit={attempt} />}
    </div>
  )
}

/* ---------- Target Radar ---------- */
const TH_K = Math.cos((13 * Math.PI) / 180) // same projection as scripts/build-maps.mjs
// how far a press may wander and still count as a tap: fingers wobble more than a mouse or trackpad click
const tapSlop = (e: { pointerType: string }) => (e.pointerType === 'touch' ? 10 : 5)

export function PinBoard({ lat, lon, thai = false, hint, onFinish, done }: { lat: number; lon: number; thai?: boolean; hint: number; onFinish: Finish; done: boolean }) {
  // world: 3600x1800 equirectangular; Thailand: 828x1510 province outlines with no names
  const W = thai ? 828 : 3600, HH = thai ? 1510 : 1800
  const [map, setMap] = useState<string[] | null>(null)
  const [view, setView] = useState({ x: 0, y: 0, w: W })
  const [pin, setPin] = useState<{ lat: number; lon: number } | null>(null)
  const [result, setResult] = useState<{ km: number } | null>(null)
  const ref = useRef<SVGSVGElement>(null)
  const drag = useRef<{ x: number; y: number; vx: number; vy: number; moved: number } | null>(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    if (thai) packObj<any>('th-map').then(m => setMap(m.provinces.map((p: any) => p.d))).catch(() => setFailed(true))
    else packObj<any>('world-map').then(m => setMap([m.d])).catch(() => setFailed(true))
  }, [thai])
  const H = (v: { w: number }) => (v.w * HH) / W
  const clamp = (v: { x: number; y: number; w: number }) => ({ w: v.w, x: Math.max(0, Math.min(W - v.w, v.x)), y: Math.max(0, Math.min(HH - H(v), v.y)) })
  const zoom = (f: number, cx = 0.5, cy = 0.5) => setView(v => {
    const w = Math.max(thai ? 90 : 240, Math.min(W, v.w * f))
    return clamp({ w, x: v.x + (v.w - w) * cx, y: v.y + (H(v) - H({ w })) * cy })
  })
  const toMap = (e: { clientX: number; clientY: number }) => {
    const r = ref.current!.getBoundingClientRect()
    return { x: view.x + ((e.clientX - r.left) / r.width) * view.w, y: view.y + ((e.clientY - r.top) / r.height) * H(view) }
  }
  // one pointer drags (or taps to pin), two pointers pinch-zoom; a gesture that ever had two fingers never drops a pin
  const pts = useRef(new Map<number, { x: number; y: number }>())
  const pinch = useRef<{ dist: number; mx: number; my: number; v: { x: number; y: number; w: number } } | null>(null)
  const viewRef = useRef(view)
  viewRef.current = view
  const startPinch = () => {
    const [a, b] = [...pts.current.values()]
    pinch.current = { dist: Math.hypot(a.x - b.x, a.y - b.y) || 1, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, v: viewRef.current }
  }
  const onDown = (e: React.PointerEvent) => {
    try { (e.currentTarget as Element).setPointerCapture?.(e.pointerId) } catch {}
    pts.current.set(e.pointerId, { x: e.clientX, y: e.clientY })
    if (pts.current.size === 1) drag.current = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: 0 }
    else { if (drag.current) drag.current.moved = Infinity; startPinch() }
  }
  const onMove = (e: React.PointerEvent) => {
    if (!pts.current.has(e.pointerId)) return
    pts.current.set(e.pointerId, { x: e.clientX, y: e.clientY })
    const r = ref.current!.getBoundingClientRect()
    const p = pinch.current
    if (p && pts.current.size >= 2) {
      const [a, b] = [...pts.current.values()]
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2
      const w = Math.max(thai ? 90 : 240, Math.min(W, p.v.w * (p.dist / (Math.hypot(a.x - b.x, a.y - b.y) || 1))))
      // keep the map point that was under the fingers' midpoint under the midpoint as it moves
      const ax = p.v.x + ((p.mx - r.left) / r.width) * p.v.w, ay = p.v.y + ((p.my - r.top) / r.height) * H(p.v)
      setView(clamp({ w, x: ax - ((mx - r.left) / r.width) * w, y: ay - ((my - r.top) / r.height) * H({ w }) }))
      return
    }
    const d = drag.current
    if (!d) return
    const dx = e.clientX - d.x, dy = e.clientY - d.y
    d.moved = Math.max(d.moved, Math.hypot(dx, dy))
    if (d.moved > tapSlop(e)) setView(v => clamp({ w: v.w, x: d.vx - (dx / r.width) * v.w, y: d.vy - (dy / r.height) * H(v) }))
  }
  const onUp = (e: React.PointerEvent) => {
    pts.current.delete(e.pointerId)
    if (pts.current.size === 1) { // one finger left after a pinch: carry on dragging from where it is, without pinning
      const [rest] = [...pts.current.values()]
      pinch.current = null
      drag.current = { x: rest.x, y: rest.y, vx: viewRef.current.x, vy: viewRef.current.y, moved: Infinity }
      return
    }
    if (pts.current.size > 1) { startPinch(); return }
    pinch.current = null
    const d = drag.current
    drag.current = null
    if (!d || d.moved > tapSlop(e) || done) return
    const m = toMap(e)
    setPin(thai ? { lat: 20.6 - m.y / 100, lon: m.x / (100 * TH_K) + 97.2 } : { lat: 90 - m.y / 10, lon: m.x / 10 - 180 })
  }
  const onCancel = (e: React.PointerEvent) => { pts.current.delete(e.pointerId); pinch.current = null; drag.current = null }
  // wheel: a trackpad pinch arrives as ctrl+wheel (zoom smoothly), a trackpad two-finger swipe as small pixel deltas (pan),
  // a mouse wheel as big notches (zoom a step). Native listener because React's wheel handler cannot stop the page from scrolling or zooming
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const onWheel = (e: WheelEvent) => {
      e.preventDefault()
      const r = el.getBoundingClientRect()
      const cx = (e.clientX - r.left) / r.width, cy = (e.clientY - r.top) / r.height
      const line = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? r.height : 1
      const dx = e.deltaX * line, dy = e.deltaY * line
      const notch = e.deltaMode !== 0 || (dx === 0 && Math.abs(dy) >= 50 && Number.isInteger(dy))
      if (e.ctrlKey) zoom(Math.exp(Math.max(-0.5, Math.min(0.5, dy * 0.01))), cx, cy)
      else if (notch) zoom(dy > 0 ? 1.25 : 0.8, cx, cy)
      else setView(v => clamp({ w: v.w, x: v.x + (dx / r.width) * v.w, y: v.y + (dy / r.height) * H(v) }))
    }
    el.addEventListener('wheel', onWheel, { passive: false })
    return () => el.removeEventListener('wheel', onWheel)
  }) // re-bound each render so it sees the current zoom/clamp
  const submit = () => {
    if (!pin || done) return
    const km = Math.round(haversineKm(pin.lat, pin.lon, lat, lon))
    const base = Math.round(10 * Math.exp(-km / (thai ? 120 : 2000)))
    const pts = Math.max(0, base - [0, 3, 6][hint])
    setResult({ km })
    onFinish(pts >= 5, { points: pts, note: 'ห่างจากตำแหน่งจริง ' + km.toLocaleString() + ' กม. · ได้ ' + pts + ' คะแนน' })
  }
  const P = (la: number, lo: number) => (thai ? { x: (lo - 97.2) * 100 * TH_K, y: (20.6 - la) * 100 } : { x: (lo + 180) * 10, y: (90 - la) * 10 })
  const r = view.w / (thai ? 25 : 90)
  const t = P(lat, lon)
  const p = pin ? P(pin.lat, pin.lon) : null
  if (failed) return <p className="fb"><Icon name="alert" size={14} />โหลดแผนที่ไม่ได้ กดข้ามข้อนี้ได้เลย</p>
  if (!map) return <div className="board-load"><div className="spinner" /></div>
  return (
    <div className="board">
      <div className="map-wrap">
        <svg
          ref={ref}
          viewBox={view.x + ' ' + view.y + ' ' + view.w + ' ' + H(view)}
          className={'map-svg ' + (thai ? 'thai-pin' : 'world')}
          role="img"
          aria-label={thai ? 'แผนที่ประเทศไทยเปล่า แตะเพื่อปักหมุด' : 'แผนที่โลกเปล่า แตะเพื่อปักหมุด'}
          onPointerDown={onDown}
          onPointerMove={onMove}
          onPointerUp={onUp}
          onPointerCancel={onCancel}
        >
          <rect x="0" y="0" width={W} height={HH} className="sea" />
          {map.map((d, i) => <path key={i} d={d} className="land" />)}
          {result && p && <line x1={p.x} y1={p.y} x2={t.x} y2={t.y} className="pin-line" strokeWidth={r * 0.35} />}
          {p && <circle cx={p.x} cy={p.y} r={r} className="pin" />}
          {result && <circle cx={t.x} cy={t.y} r={r} className="pin truth" />}
        </svg>
        <div className="map-ctl">
          <button type="button" className="icon-btn" onClick={() => zoom(0.6)} aria-label="ซูมเข้า"><span aria-hidden>+</span></button>
          <button type="button" className="icon-btn" onClick={() => zoom(1.6)} aria-label="ซูมออก"><span aria-hidden>−</span></button>
        </div>
      </div>
      <div className="board-info">
        {!done && <p className="muted small">แตะหรือคลิกเพื่อปักหมุด · ลากเพื่อเลื่อน · ซูมด้วยการจีบนิ้ว ปุ่ม + − หรือล้อเมาส์</p>}
        {!done ? (
          <button type="button" className="btn btn-pri" disabled={!pin} onClick={submit}><Icon name="map-pin" size={16} />{pin ? 'ยืนยันตำแหน่งนี้' : 'แตะแผนที่เพื่อปักหมุด'}</button>
        ) : result ? <p className="note"><Icon name="map-pin" size={16} />หมุดแดง = ที่คุณปัก · หมุดเขียว = ตำแหน่งจริง ห่าง {result.km.toLocaleString()} กม.</p> : null}
      </div>
    </div>
  )
}

/* ---------- Metro Connect ---------- */
function ink(hex: string) {
  const h = hex.replace('#', '')
  const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16)
  const l = 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)
  return l > 160 ? '#121310' : '#FFFFFF'
}
export function MetroBoard({ stations, color, hint, onFinish, done }: { stations: MetroStation[]; color: string; hint: number; onFinish: Finish; done: boolean }) {
  const box = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ w: 320, h: 240 })
  const [filled, setFilled] = useState<number[]>([0]) // the first station is given
  const [wrong, setWrong] = useState(0)
  const [msg, setMsg] = useState<string | null>(null)
  const [sel, setSel] = useState<number | null>(null)
  const [drag, setDrag] = useState<{ i: number; x: number; y: number; moved: boolean } | null>(null)
  const start = useRef({ x: 0, y: 0 })
  const dragRef = useRef<{ i: number; moved: boolean } | null>(null)
  const finished = useRef(false)
  const autoed = useRef(false)
  const chips = useMemo(() => shuffle(stations.map((_, i) => i).slice(1)), [stations])
  useEffect(() => {
    const el = box.current
    if (!el) return
    const ro = new ResizeObserver(() => setSize({ w: el.clientWidth, h: el.clientHeight }))
    ro.observe(el)
    setSize({ w: el.clientWidth, h: el.clientHeight })
    return () => ro.disconnect()
  }, [])
  const pos = (i: number) => ({ x: (stations[i].x / 100) * size.w, y: (stations[i].y / 100) * size.h })

  const place = useCallback((chip: number, dot: number) => {
    if (done || finished.current || filled.includes(dot) || filled.includes(chip)) return
    setSel(null)
    if (chip === dot) {
      setMsg(null)
      setFilled(f => {
        const n = [...f, dot]
        if (n.length === stations.length && !finished.current) { finished.current = true; setTimeout(() => onFinish(true, { note: 'วางครบทุกสถานี' }), 0) }
        return n
      })
    } else {
      const w = wrong + 1
      setWrong(w)
      setMsg('ชื่อนี้ไม่ใช่สถานีตรงนี้')
    }
  }, [done, filled, stations.length, wrong, onFinish])

  useEffect(() => {
    if (hint >= 2 && !autoed.current && !done && !finished.current) {
      autoed.current = true
      const nx = stations.findIndex((_, i) => !filled.includes(i))
      if (nx > 0) place(nx, nx)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [hint])

  const down = (e: React.PointerEvent, i: number) => {
    if (done) return
    try { (e.currentTarget as Element).setPointerCapture?.(e.pointerId) } catch {}
    start.current = { x: e.clientX, y: e.clientY }
    dragRef.current = { i, moved: false }
    setDrag({ i, x: e.clientX, y: e.clientY, moved: false })
  }
  const move = (e: React.PointerEvent) => {
    if (dragRef.current && Math.hypot(e.clientX - start.current.x, e.clientY - start.current.y) > 8) dragRef.current.moved = true
    setDrag(d => d && { ...d, x: e.clientX, y: e.clientY, moved: d.moved || Math.hypot(e.clientX - start.current.x, e.clientY - start.current.y) > 8 })
  }
  const up = (e: React.PointerEvent) => {
    const d = dragRef.current
    dragRef.current = null
    setDrag(null)
    if (!d) return
    if (!d.moved) { setSel(s => (s === d.i ? null : d.i)); return }
    const r = box.current!.getBoundingClientRect()
    let best = -1, bd = 1e9
    stations.forEach((_, k) => {
      if (filled.includes(k)) return
      const p = pos(k)
      const dist = Math.hypot(e.clientX - (r.left + p.x), e.clientY - (r.top + p.y))
      if (dist < bd) { bd = dist; best = k }
    })
    if (best >= 0 && bd <= 56) place(d.i, best)
  }

  const d = 'M' + stations.map((_, i) => { const p = pos(i); return p.x.toFixed(1) + ' ' + p.y.toFixed(1) }).join('L')
  return (
    <div className="board">
      <div ref={box} className="mc" role="application" aria-label="แผนผังสายรถไฟฟ้า">
        <svg className="metro-svg" width={size.w} height={size.h}>
          <path d={d} className="track" style={{ stroke: color }} />
        </svg>
        {stations.map((s, i) => {
          const p = pos(i)
          const on = filled.includes(i)
          const ring = s.ix.length ? 'linear-gradient(90deg, ' + [s.color, ...s.ix].map((c, k, a) => c + ' ' + (k / a.length) * 100 + '% ' + ((k + 1) / a.length) * 100 + '%').join(',') + ')' : s.color
          return (
            <div key={s.id}>
              <button type="button" className={'mc-dot' + (on ? ' on' : '') + (sel !== null && !on ? ' target' : '')} style={{ left: p.x, top: p.y, background: ring }} onClick={() => sel !== null && place(sel, i)} disabled={on || done} aria-label={on ? s.th : 'ช่องว่างสถานีที่ ' + (i + 1)}>
                <span style={{ background: on ? s.color : '#fff', color: '#121310' }}>{!on && hint >= 1 ? Array.from(s.th)[0] : ''}</span>
              </button>
              {on && <span className={'mc-lbl ' + (i % 2 === 0 ? 'up' : 'dn') + (i === 0 ? ' first' : i === stations.length - 1 ? ' last' : '')} style={{ left: p.x, top: p.y, background: s.color, color: ink(s.color) }}>{s.th}</span>}
            </div>
          )
        })}
      </div>
      <div className="mc-chips" aria-label="ชื่อสถานีที่ต้องวาง">
        {chips.map(i => {
          const used = filled.includes(i)
          return (
            <button key={i} type="button" className={'mc-chip' + (used ? ' used' : '') + (sel === i ? ' sel' : '') + (drag?.i === i && drag.moved ? ' lift' : '')} disabled={used || done} onPointerDown={e => down(e, i)} onPointerMove={move} onPointerUp={up} onPointerCancel={() => { dragRef.current = null; setDrag(null) }}>
              {stations[i].th}
            </button>
          )
        })}
      </div>
      {drag?.moved && <div className="mc-ghost" style={{ left: drag.x, top: drag.y }}>{stations[drag.i].th}</div>}
      <div className="board-info">
        <p className="muted small">ลากชื่อไปวางบนวงกลม หรือแตะชื่อแล้วแตะวงกลม · วางแล้ว {filled.length - 1}/{stations.length - 1}{hint >= 1 ? ' · วงกลมแสดงตัวอักษรแรกของชื่อ' : ''}</p>
        {msg && <p className="fb"><Icon name="alert" size={14} />{msg}</p>}
      </div>
    </div>
  )
}

/* ---------- YouTube Video Stage (MV & Dance) ---------- */
type YTPlayer = {
  playVideo: () => void
  pauseVideo: () => void
  seekTo: (sec: number, allowSeekAhead?: boolean) => void
  mute: () => void
  unMute: () => void
  setVolume: (vol: number) => void
  getDuration: () => number
  getCurrentTime: () => number
  getPlayerState: () => number
  destroy: () => void
  unloadModule?: (name: string) => void
}
type YTNamespace = {
  Player: new (el: HTMLElement, opts: Record<string, unknown>) => YTPlayer
  PlayerState?: { UNSTARTED: number; ENDED: number; PLAYING: number; PAUSED: number; BUFFERING: number; CUED: number }
}
declare global {
  interface Window {
    YT?: YTNamespace
    onYouTubeIframeAPIReady?: () => void
  }
}

let ytApiPromise: Promise<YTNamespace> | null = null
function loadYouTubeApi(): Promise<YTNamespace> {
  if (typeof window === 'undefined') return Promise.reject(new Error('no window'))
  if (window.YT?.Player) return Promise.resolve(window.YT)
  if (ytApiPromise) return ytApiPromise
  ytApiPromise = new Promise<YTNamespace>((resolve, reject) => {
    const prev = window.onYouTubeIframeAPIReady
    // drop a failed script tag, or the next question will not request it again
    const dropScript = () => document.querySelector('script[src*="youtube.com/iframe_api"]')?.remove()
    const timeout = setTimeout(() => {
      ytApiPromise = null
      dropScript()
      reject(new Error('YouTube API timeout'))
    }, 10000)
    window.onYouTubeIframeAPIReady = () => {
      clearTimeout(timeout)
      prev?.()
      if (window.YT?.Player) resolve(window.YT)
      else {
        ytApiPromise = null
        reject(new Error('YouTube API unavailable'))
      }
    }
    if (!document.querySelector('script[src*="youtube.com/iframe_api"]')) {
      const s = document.createElement('script')
      s.src = 'https://www.youtube.com/iframe_api'
      s.async = true
      s.onerror = () => {
        clearTimeout(timeout)
        ytApiPromise = null
        dropScript()
        reject(new Error('YouTube API script failed'))
      }
      document.head.appendChild(s)
    }
  })
  return ytApiPromise
}

// Uploaders can switch captions on by default, and cc_load_policy alone does not always win: unload the caption module too.
function hideCaptions(p: YTPlayer) {
  try { p.unloadModule?.('captions') } catch {}
  try { p.unloadModule?.('cc') } catch {}
}

export function VideoStage({
  video,
  unmuted,
  filter,
  mirror,
  done,
  replayTick,
  onReadyStatus,
}: {
  video: NonNullable<Stage['video']>
  unmuted: boolean
  filter?: string
  mirror?: boolean
  done: boolean
  replayTick: number
  onReadyStatus?: (failed: boolean) => void
}) {
  const mountRef = useRef<HTMLDivElement>(null)
  const playerRef = useRef<YTPlayer | null>(null)
  const clipTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const blockTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const seekTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const startSecRef = useRef<number | null>(video.start > 0 ? video.start : null)
  const unmutedRef = useRef(unmuted)
  // shown with the error message so a player's screenshot tells us why it failed
  const errRef = useRef('play')
  const doneRef = useRef(done)
  const seekingRef = useRef(false)
  const [status, setStatus] = useState<'loading' | 'playing' | 'paused' | 'blocked' | 'error'>('loading')

  unmutedRef.current = unmuted
  doneRef.current = done

  const clearTimers = useCallback(() => {
    if (clipTimerRef.current) { clearTimeout(clipTimerRef.current); clipTimerRef.current = null }
    if (blockTimerRef.current) { clearTimeout(blockTimerRef.current); blockTimerRef.current = null }
    if (seekTimerRef.current) { clearTimeout(seekTimerRef.current); seekTimerRef.current = null }
  }, [])

  const resolveStartSec = useCallback((p: YTPlayer) => {
    if (startSecRef.current != null) return startSecRef.current
    const total = p.getDuration?.() ?? 0
    if (total > 0) {
      const maxStart = Math.max(0, total - video.dur)
      const pct = video.startPct ?? 0.25
      startSecRef.current = Math.round(Math.min(maxStart, total * pct))
      return startSecRef.current
    }
    return video.start
  }, [video.dur, video.start, video.startPct])

  const syncAudio = useCallback((p: YTPlayer, withSound: boolean) => {
    try {
      if (withSound) {
        p.unMute()
        p.setVolume(Math.round(getVolume() * 100))
      } else {
        p.mute()
      }
    } catch {}
  }, [])

  const playSnippet = useCallback((withSound: boolean) => {
    const p = playerRef.current
    if (!p) return
    clearTimers()
    hideCaptions(p)
    const startSec = resolveStartSec(p)
    syncAudio(p, withSound)
    seekingRef.current = true
    setStatus('loading')
    try {
      p.seekTo(startSec, true)
      p.playVideo()
    } catch {
      setStatus('error')
      onReadyStatus?.(true)
    }
    blockTimerRef.current = setTimeout(() => {
      const st = p.getPlayerState?.()
      if (st === -1 || st === 2 || st === 5) setStatus('blocked')
    }, 1800)
  }, [clearTimers, onReadyStatus, resolveStartSec, syncAudio])

  useEffect(() => {
    let alive = true
    const mountEl = mountRef.current
    startSecRef.current = video.start > 0 ? video.start : null
    setStatus('loading')
    onReadyStatus?.(false)

    // YouTube refuses embeds with no referrer (error 153). The site stays 'no-referrer' otherwise: translate.google.com audio needs it.
    const referrer = document.querySelector('meta[name="referrer"]')
    referrer?.setAttribute('content', 'strict-origin-when-cross-origin')

    loadYouTubeApi()
      .then(YT => {
        if (!alive || !mountEl) return
        mountEl.innerHTML = ''
        const slot = document.createElement('div')
        mountEl.appendChild(slot)

        const player = new YT.Player(slot, {
          host: 'https://www.youtube-nocookie.com',
          videoId: video.yt,
          width: '100%',
          height: '100%',
          playerVars: {
            autoplay: 1,
            controls: 0,
            disablekb: 1,
            modestbranding: 1,
            rel: 0,
            playsinline: 1,
            mute: 1,
            iv_load_policy: 3,
            cc_load_policy: 0, // no captions: lyric subtitles would give the song away
            fs: 0,
            origin: window.location.origin,
          },
          events: {
            onReady: () => {
              if (!alive) return
              playerRef.current = player
              playSnippet(unmutedRef.current || doneRef.current)
            },
            onStateChange: (ev: { data: number }) => {
              if (!alive) return
              const beginPlaying = () => {
                hideCaptions(player)
                seekingRef.current = false
                clearTimers()
                syncAudio(player, unmutedRef.current || doneRef.current)
                setStatus('playing')
                if (!doneRef.current) {
                  clipTimerRef.current = setTimeout(() => {
                    if (!alive || doneRef.current) return
                    try { player.pauseVideo() } catch {}
                    setStatus('paused')
                  }, video.dur * 1000)
                }
              }
              if (ev.data === 1) {
                // Ensure we landed near startSec before unveiling and counting down the snippet duration
                if (startSecRef.current == null) {
                  const computed = resolveStartSec(player)
                  if (computed > 2 && Math.abs((player.getCurrentTime?.() ?? 0) - computed) > 2) {
                    seekingRef.current = true
                    player.seekTo(computed, true)
                    if (seekTimerRef.current) clearTimeout(seekTimerRef.current)
                    seekTimerRef.current = setTimeout(() => {
                      if (alive && seekingRef.current && player.getPlayerState?.() === 1) beginPlaying()
                    }, 600)
                    return
                  }
                } else if (seekingRef.current && startSecRef.current > 2 && Math.abs((player.getCurrentTime?.() ?? 0) - startSecRef.current) > 3) {
                  player.seekTo(startSecRef.current, true)
                  if (seekTimerRef.current) clearTimeout(seekTimerRef.current)
                  seekTimerRef.current = setTimeout(() => {
                    if (alive && seekingRef.current && player.getPlayerState?.() === 1) beginPlaying()
                  }, 600)
                  return
                }
                beginPlaying()
              } else if ((ev.data === 0 || (ev.data === 2 && !seekingRef.current)) && !doneRef.current) {
                // ended, or paused by anything (our timer, the browser in a background tab): cover YouTube's own
                // pause screen, its "More videos" thumbnails can give the answer away
                clearTimers()
                setStatus('paused')
              }
            },
            onError: (ev: { data: number }) => {
              if (!alive) return
              errRef.current = 'YT' + ev.data
              clearTimers()
              setStatus('error')
              onReadyStatus?.(true)
            },
          },
        })
        playerRef.current = player
      })
      .catch((e: Error) => {
        if (!alive) return
        errRef.current = e.message
        setStatus('error')
        onReadyStatus?.(true)
      })

    return () => {
      alive = false
      referrer?.setAttribute('content', 'no-referrer')
      clearTimers()
      try { playerRef.current?.destroy() } catch {}
      playerRef.current = null
      if (mountEl) mountEl.innerHTML = ''
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [video.yt])

  // Sync volume with VolumeControl / Alt+Arrow keys
  useEffect(() => {
    const onVol = () => {
      const p = playerRef.current
      if (p && (unmutedRef.current || doneRef.current)) {
        try { p.setVolume(Math.round(getVolume() * 100)) } catch {}
      }
    }
    window.addEventListener('tk-vol', onVol)
    return () => window.removeEventListener('tk-vol', onVol)
  }, [])

  // Unmute & replay when Hint 2 turns sound on during question phase
  const prevUnmuted = useRef(unmuted)
  useEffect(() => {
    if (!prevUnmuted.current && unmuted && !done && playerRef.current && status !== 'error') {
      playSnippet(true)
    }
    prevUnmuted.current = unmuted
  }, [unmuted, done, status, playSnippet])

  // On reveal (done = true): show full video without overlays/filters and play with sound
  const prevDone = useRef(done)
  useEffect(() => {
    if (!prevDone.current && done && playerRef.current && status !== 'error') {
      clearTimers()
      syncAudio(playerRef.current, true)
      try { playerRef.current.playVideo() } catch {}
      setStatus('playing')
    }
    prevDone.current = done
  }, [done, status, clearTimers, syncAudio])

  // External replay signal (Alt+S or "ดูอีกครั้ง" button)
  const prevTick = useRef(replayTick)
  useEffect(() => {
    if (replayTick !== prevTick.current) {
      prevTick.current = replayTick
      if (playerRef.current && status !== 'error') playSnippet(unmuted || done)
    }
  }, [replayTick, unmuted, done, status, playSnippet])

  if (status === 'error') {
    return <div className="stage-img-bad"><Icon name="alert" />โหลดวิดีโอไม่ได้ กดข้ามได้เลย (รหัส: {errRef.current})</div>
  }

  const activeFilter = done ? undefined : filter
  const activeMirror = done ? false : mirror

  return (
    <div className="video-box" aria-label="วิดีโอโจทย์">
      <div
        ref={mountRef}
        className="video-frame"
        style={{
          ...(activeFilter ? { filter: activeFilter } : {}),
          ...(activeMirror ? { transform: 'scaleX(-1)' } : {}),
        }}
      />
      {!done && (
        <>
          <div className="video-shield" aria-hidden="true" />
          <div className="video-mask-top" aria-hidden="true" />
          {/* many MVs have the lyrics burned into the picture near the bottom: blur that band until the answer */}
          {video.maskBottom && <div className="video-mask-bottom" aria-hidden="true" />}
          {status === 'loading' && (
            <div className="video-curtain">
              <div className="spinner" aria-label="กำลังโหลดวิดีโอ" />
            </div>
          )}
          {status === 'blocked' && (
            <div className="video-curtain">
              <button type="button" className="sound" onClick={() => playSnippet(unmuted)}>
                <Icon name="play" size={20} /><span>แตะเพื่อเล่นวิดีโอ</span>
              </button>
            </div>
          )}
          {status === 'paused' && (
            <div className="video-curtain">
              <p className="video-curtain-msg">จบช่วงตัวอย่าง {video.dur} วินาทีแล้ว</p>
              <button type="button" className="btn btn-pri" onClick={() => playSnippet(unmuted)}>
                <Icon name="replay" size={16} />ดูอีกครั้ง<em className="kbd">Alt+S</em>
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
