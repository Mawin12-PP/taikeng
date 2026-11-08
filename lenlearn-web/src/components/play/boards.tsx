'use client'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { SearchInput } from './inputs'
import { pack, packObj } from '@/lib/data'
import { bfs } from '@/lib/games-extra'
import type { MetroStation, Option, WordleRow } from '@/lib/types'
import { haversineKm, mulberry, shuffle } from '@/lib/util'

export type Finish = (ok: boolean, opts?: { points?: number; note?: string }) => void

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
      <p className="muted small">เหลืออีก {Math.max(0, max - rows.length)} ครั้ง · เขียว = ตรง · เหลือง = ใกล้เคียง · เทา = ไม่ตรง</p>
    </div>
  )
}

/* ---------- two answers (mashup) ---------- */
export function Search2Input({ options, placeholder, onSubmit }: { options: Option[]; placeholder?: string; onSubmit: (v: string) => void }) {
  const [sel, setSel] = useState<(Option | null)[]>([null, null])
  const [active, setActive] = useState(0)
  const set = (v: string) => {
    const o = options.find(x => x.value === v) ?? null
    setSel(s => { const n = s.slice(); n[active] = o; return n })
    setActive(a => (a === 0 && !sel[1] ? 1 : a))
  }
  const ready = sel[0] && sel[1]
  return (
    <div className="search2">
      <div className="pick2">
        {[0, 1].map(i => (
          <button key={i} type="button" className={'pick' + (active === i ? ' on' : '')} onClick={() => setActive(i)}>
            <small>เพลงที่ {i + 1}</small>
            <b>{sel[i]?.label ?? 'แตะแล้วพิมพ์ชื่อ'}</b>
            {sel[i]?.sub && <small>{sel[i]?.sub}</small>}
          </button>
        ))}
      </div>
      <SearchInput key={active + '-' + (sel[active]?.value ?? '')} options={options} placeholder={placeholder} onSubmit={set} />
      <button type="button" className="btn btn-pri" disabled={!ready} onClick={() => onSubmit(JSON.stringify([sel[0]!.value, sel[1]!.value]))}>ตรวจคำตอบ</button>
    </div>
  )
}

/* ---------- picture reveal ---------- */
export function RevealStage({ src, mode, seed, progress, onBad }: { src: string; mode: 'jigsaw' | 'unblur' | 'zoom'; seed: number; progress: number; onBad: () => void }) {
  const cols = 5, rowsN = 4
  const order = useMemo(() => shuffle(Array.from({ length: cols * rowsN }, (_, i) => i), mulberry(seed)), [seed])
  const hidden = new Set(order.slice(0, Math.max(0, Math.round((1 - progress) * cols * rowsN))))
  const p = Math.min(1, Math.max(0, progress))
  return (
    <div className="reveal-box" aria-label="ภาพปริศนา">
      <img
        src={src}
        alt=""
        referrerPolicy="no-referrer"
        onError={onBad}
        style={mode === 'unblur' ? { filter: 'blur(' + (1 - p) * 26 + 'px)', transform: 'scale(1.08)' } : mode === 'zoom' ? { transform: 'scale(' + (1 + (1 - p) * 4) + ')', transformOrigin: '38% 42%' } : undefined}
      />
      {mode === 'jigsaw' && (
        <div className="jig" style={{ gridTemplateColumns: 'repeat(' + cols + ', 1fr)' }}>
          {Array.from({ length: cols * rowsN }, (_, i) => <i key={i} className={hidden.has(i) ? 'on' : ''} />)}
        </div>
      )}
      <span className="reveal-tag">{mode === 'jigsaw' ? 'จิ๊กซอว์' : mode === 'unblur' ? 'ภาพเบลอ' : 'ซูมถอย'}</span>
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
  const centroid = useMemo(() => new Map((map?.shapes ?? []).map(p => [p.id, p])), [map])
  const nextOnPath = useMemo(() => (adj.size ? bfs(adj, last, end)[1] ?? null : null), [adj, last, end])
  const options = useMemo<Option[]>(() => nodes.filter(n => adj.has(n.id)).map(n => ({ value: n.id, label: n.label, sub: n.sub, aliases: [n.sub] })), [nodes, adj])

  const attempt = useCallback((id: string) => {
    if (done || finished.current || !adj.size) return
    if (chain.includes(id)) { setMsg(label(id) + ' อยู่ในเส้นทางแล้ว'); return }
    if (!(adj.get(last) ?? []).includes(id)) {
      const w = wrong + 1
      setWrong(w)
      setMsg(label(id) + ' ไม่ติดกับ ' + label(last) + ' (เหลือ ' + (5 - w) + ' ครั้ง)')
      if (w >= 5) { finished.current = true; onFinish(false) }
      return
    }
    const next = [...chain, id]
    setChain(next)
    setMsg(null)
    if (id === end) { finished.current = true; onFinish(true, { note: 'ใช้ ' + (next.length - 1) + ' ก้าว (สั้นที่สุด ' + shortest + ')' }); return }
    if (next.length - 1 >= shortest + 4) { finished.current = true; onFinish(false, { note: 'ก้าวเยอะเกินไป' }) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [done, adj, chain, last, wrong, end, shortest, onFinish, nm])

  const dir = useMemo(() => {
    const a = centroid.get(last), b = centroid.get(end)
    if (!a || !b) return ''
    const ang = (Math.atan2(a.cy - b.cy, b.cx - a.cx) * 180) / Math.PI
    const dn = ['ทิศตะวันออก', 'ทิศตะวันออกเฉียงเหนือ', 'ทิศเหนือ', 'ทิศตะวันตกเฉียงเหนือ', 'ทิศตะวันตก', 'ทิศตะวันตกเฉียงใต้', 'ทิศใต้', 'ทิศตะวันออกเฉียงใต้']
    return dn[Math.round(((ang + 360) % 360) / 45) % 8]
  }, [centroid, last, end])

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
          return <path key={p.id} d={p.d} className={cls} onClick={() => attempt(p.id)}><title>{label(p.id)}</title></path>
        })}
        {chain.slice(1).map((n, i) => {
          const a = centroid.get(chain[i]), b = centroid.get(n)
          return a && b ? <line key={n} x1={a.cx} y1={a.cy} x2={b.cx} y2={b.cy} className="link" style={world ? { strokeWidth: 9 } : undefined} /> : null
        })}
        {[...new Set([start, end, ...chain])].map(n => {
          const c = centroid.get(n)
          return c ? <text key={n} x={c.cx} y={c.cy} className={'lbl' + (n === end ? ' end' : '')} style={{ fontSize: fs }} textAnchor="middle">{label(n)}</text> : null
        })}
      </svg>
      <div className="board-info">
        <p className="chain-path" aria-live="polite">{chain.map(label).join(' → ')}</p>
        {hint >= 1 && !done && dir && <p className="hint-out"><Icon name="compass" size={14} />ปลายทาง {label(end)} อยู่{dir}ของ {label(last)}</p>}
        {hint >= 2 && !done && nextOnPath && <p className="hint-out"><Icon name="bulb" size={14} />ก้าวถัดไปที่สั้นที่สุดคือ {label(nextOnPath)}</p>}
        {msg && <p className="fb"><Icon name="alert" size={14} />{msg}</p>}
      </div>
      {!done && <SearchInput key={chain.length + '-' + wrong} options={options} placeholder={'พิมพ์' + (world ? 'ประเทศ' : 'จังหวัด') + 'ที่ติดกับ ' + label(last)} onSubmit={attempt} />}
    </div>
  )
}

/* ---------- Target Radar ---------- */
export function PinBoard({ lat, lon, hint, onFinish, done }: { lat: number; lon: number; hint: number; onFinish: Finish; done: boolean }) {
  const [map, setMap] = useState<{ w: number; h: number; d: string } | null>(null)
  const [view, setView] = useState({ x: 0, y: 0, w: 3600 })
  const [pin, setPin] = useState<{ lat: number; lon: number } | null>(null)
  const [result, setResult] = useState<{ km: number } | null>(null)
  const ref = useRef<SVGSVGElement>(null)
  const drag = useRef<{ x: number; y: number; vx: number; vy: number; moved: number } | null>(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => { packObj<any>('world-map').then(setMap).catch(() => setFailed(true)) }, [])
  const H = (v: { w: number }) => v.w / 2
  const clamp = (v: { x: number; y: number; w: number }) => ({ w: v.w, x: Math.max(0, Math.min(3600 - v.w, v.x)), y: Math.max(0, Math.min(1800 - H(v), v.y)) })
  const zoom = (f: number, cx = 0.5, cy = 0.5) => setView(v => {
    const w = Math.max(240, Math.min(3600, v.w * f))
    return clamp({ w, x: v.x + (v.w - w) * cx, y: v.y + (H(v) - H({ w })) * cy })
  })
  const toMap = (e: { clientX: number; clientY: number }) => {
    const r = ref.current!.getBoundingClientRect()
    return { x: view.x + ((e.clientX - r.left) / r.width) * view.w, y: view.y + ((e.clientY - r.top) / r.height) * H(view) }
  }
  const onDown = (e: React.PointerEvent) => { try { (e.currentTarget as Element).setPointerCapture?.(e.pointerId) } catch {} drag.current = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: 0 } }
  const onMove = (e: React.PointerEvent) => {
    const d = drag.current
    if (!d) return
    const r = ref.current!.getBoundingClientRect()
    const dx = e.clientX - d.x, dy = e.clientY - d.y
    d.moved = Math.max(d.moved, Math.hypot(dx, dy))
    if (d.moved > 6) setView(v => clamp({ w: v.w, x: d.vx - (dx / r.width) * v.w, y: d.vy - (dy / r.height) * H(v) }))
  }
  const onUp = (e: React.PointerEvent) => {
    const d = drag.current
    drag.current = null
    if (!d || d.moved > 6 || done) return
    const m = toMap(e)
    setPin({ lat: 90 - m.y / 10, lon: m.x / 10 - 180 })
  }
  const submit = () => {
    if (!pin || done) return
    const km = Math.round(haversineKm(pin.lat, pin.lon, lat, lon))
    const base = Math.round(10 * Math.exp(-km / 2000))
    const pts = Math.max(0, base - [0, 3, 6][hint])
    setResult({ km })
    onFinish(pts >= 5, { points: pts, note: 'ห่างจากตำแหน่งจริง ' + km.toLocaleString() + ' กม. · ได้ ' + pts + ' คะแนน' })
  }
  const P = (la: number, lo: number) => ({ x: (lo + 180) * 10, y: (90 - la) * 10 })
  const r = view.w / 90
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
          className="map-svg world"
          role="img"
          aria-label="แผนที่โลกเปล่า แตะเพื่อปักหมุด"
          onPointerDown={onDown}
          onPointerMove={onMove}
          onPointerUp={onUp}
          onPointerCancel={() => (drag.current = null)}
          onWheel={e => { const rect = ref.current!.getBoundingClientRect(); zoom(e.deltaY > 0 ? 1.25 : 0.8, (e.clientX - rect.left) / rect.width, (e.clientY - rect.top) / rect.height) }}
        >
          <rect x="0" y="0" width="3600" height="1800" className="sea" />
          <path d={map.d} className="land" />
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
        {hint >= 1 && !done && <p className="muted small">ลากเพื่อเลื่อนแผนที่ แตะเพื่อปักหมุด ใช้ปุ่ม + − หรือเลื่อนล้อเมาส์เพื่อซูม</p>}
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
  const [size, setSize] = useState({ w: 320, h: 300 })
  const [conn, setConn] = useState<number[]>([0])
  const [wrong, setWrong] = useState(0)
  const [ptr, setPtr] = useState<{ x: number; y: number } | null>(null)
  const [msg, setMsg] = useState<string | null>(null)
  const finished = useRef(false)
  const autoed = useRef(false)
  useEffect(() => {
    const el = box.current
    if (!el) return
    const ro = new ResizeObserver(() => setSize({ w: el.clientWidth, h: el.clientHeight }))
    ro.observe(el)
    setSize({ w: el.clientWidth, h: el.clientHeight })
    return () => ro.disconnect()
  }, [])
  const pos = (i: number) => ({ x: (stations[i].x / 100) * size.w, y: (stations[i].y / 100) * size.h })
  const head = conn[conn.length - 1]
  const complete = conn.length === stations.length

  const link = useCallback((to: number) => {
    setConn(c => {
      const n = [...c, to]
      if (n.length === stations.length && !finished.current) { finished.current = true; setTimeout(() => onFinish(true, { note: 'ต่อรางครบทุกสถานี' }), 0) }
      return n
    })
  }, [stations.length, onFinish])

  useEffect(() => {
    if (hint >= 2 && !autoed.current && !done && !finished.current) { autoed.current = true; link(conn.length) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [hint])

  const down = (e: React.PointerEvent) => {
    if (done || complete) return
    const r = box.current!.getBoundingClientRect()
    const x = e.clientX - r.left, y = e.clientY - r.top
    const h = pos(head)
    if (Math.hypot(x - h.x, y - h.y) > 56) return
    try { (e.currentTarget as Element).setPointerCapture?.(e.pointerId) } catch {}
    setPtr({ x, y: e.pointerType === 'touch' ? y - 18 : y })
  }
  const move = (e: React.PointerEvent) => {
    if (!ptr) return
    const r = box.current!.getBoundingClientRect()
    setPtr({ x: e.clientX - r.left, y: e.pointerType === 'touch' ? e.clientY - r.top - 18 : e.clientY - r.top })
  }
  const nearest = (p: { x: number; y: number }) => {
    let best = -1, bd = 1e9
    stations.forEach((_, i) => { if (conn.includes(i)) return; const q = pos(i); const d = Math.hypot(p.x - q.x, p.y - q.y); if (d < bd) { bd = d; best = i } })
    return bd <= 38 ? best : -1
  }
  const up = () => {
    if (!ptr) return
    const i = nearest(ptr)
    setPtr(null)
    if (i < 0) return
    if (i === conn.length) { setMsg(null); link(i) }
    else {
      const w = wrong + 1
      setWrong(w)
      setMsg('สถานีนี้ไม่ใช่สถานีถัดไป (เหลือ ' + (3 - w) + ' ครั้ง)')
      if (w >= 3 && !finished.current) { finished.current = true; onFinish(false) }
    }
  }
  const snap = ptr ? nearest(ptr) : -1
  const pts = conn.map(pos)
  const d = pts.length > 1 ? 'M' + pts.map(p => p.x.toFixed(1) + ' ' + p.y.toFixed(1)).join('L') : ''
  return (
    <div className="board">
      <div ref={box} className="metro" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={() => setPtr(null)} role="application" aria-label="แผงต่อรางรถไฟฟ้า">
        <svg className="metro-svg" width={size.w} height={size.h}>
          {d && <path d={d} className="track" style={{ stroke: color, filter: 'drop-shadow(0 0 5px ' + color + ')' }} />}
          {ptr && <line x1={pos(head).x} y1={pos(head).y} x2={snap >= 0 ? pos(snap).x : ptr.x} y2={snap >= 0 ? pos(snap).y : ptr.y} className="drag-line" style={{ stroke: color }} />}
          {ptr && <circle cx={ptr.x} cy={ptr.y} r="9" fill={color} fillOpacity=".35" stroke={color} />}
          {complete && d && (
            <g>
              <path id="metro-path" d={d} fill="none" />
              <rect width="22" height="12" rx="4" x="-11" y="-6" fill="#121310" stroke={color} strokeWidth="2">
                <animateMotion dur="3.2s" repeatCount="indefinite" rotate="auto"><mpath href="#metro-path" /></animateMotion>
              </rect>
            </g>
          )}
        </svg>
        {stations.map((s, i) => {
          const p = pos(i)
          const on = conn.includes(i)
          const nextHint = hint >= 1 && i === conn.length && !done
          const ringBg = s.ix.length ? 'linear-gradient(90deg, ' + [s.color, ...s.ix].map((c, k, a) => c + ' ' + (k / a.length) * 100 + '% ' + ((k + 1) / a.length) * 100 + '%').join(',') + ')' : s.color
          return (
            <div key={s.id} className={'st' + (i === head && !complete ? ' head' : '') + (snap === i ? ' snap' : '') + (nextHint ? ' hintnext' : '') + (on ? ' on' : '')} style={{ left: p.x, top: p.y, background: ringBg }}>
              <span style={{ background: s.color, color: ink(s.color) }}>{s.th}</span>
            </div>
          )
        })}
      </div>
      <div className="board-info">
        <p className="muted small">เริ่มที่ {stations[0].th} · แตะสถานีที่เรืองแสงแล้วลากไปสถานีถัดไป ต่อแล้ว {conn.length - 1}/{stations.length - 1} ช่วง</p>
        {msg && <p className="fb"><Icon name="alert" size={14} />{msg}</p>}
      </div>
    </div>
  )
}
