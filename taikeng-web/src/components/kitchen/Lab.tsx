'use client'
// Phase 0 of the kitchen game: prove the phone -> shared screen link before building any game.
// Screen: dots follow each phone's joystick, with latency and loss numbers. Pad: the joystick the game will use.
import { useEffect, useRef, useState } from 'react'
import { newRoomCode, cleanCode } from '@/lib/bg/net'
import { openKitchenHost, openKitchenPad, type KitchenHost, type KitchenPad, type LinkMode } from '@/lib/kitchen/rtc'
import { QrCode } from '@/components/party/QrCode'
import { partyLive } from '@/lib/party'

const COLORS = ['#e63946', '#2a9d8f', '#f4a261', '#6a4c93', '#118ab2', '#ef476f']
const MODE_LABEL: Record<LinkMode, string> = { none: 'กำลังเชื่อม', rtc: 'ตรง (WebRTC)', relay: 'สำรอง (Supabase)' }
const ARENA_W = 16, ARENA_H = 9, SPEED = 4, DEADMAN_MS = 500

export function KitchenLab({ pad }: { pad?: string }) {
  const code = pad ? cleanCode(pad) : ''
  return code.length === 4 ? <LabPad code={code} /> : <LabScreen />
}

/* ---------------- shared screen ---------------- */

type Peer = {
  id: string; color: string; x: number; y: number; vx: number; vy: number
  mode: LinkMode; rtt: number; last: number; lastSeq: number; rx: number; lost: number; win: number[]
}
type Row = { id: string; color: string; mode: LinkMode; rtt: number; rate: number; age: number; lost: number; rx: number }

function LabScreen() {
  const [code, setCode] = useState('')
  const [rows, setRows] = useState<Row[]>([])
  const cvs = useRef<HTMLCanvasElement>(null)
  const peers = useRef(new Map<string, Peer>())
  const host = useRef<KitchenHost | null>(null)

  useEffect(() => {
    let c = ''
    try { c = sessionStorage.getItem('tk-kitchen-lab') ?? '' } catch {}
    if (!c) { c = newRoomCode(); try { sessionStorage.setItem('tk-kitchen-lab', c) } catch {} }
    setCode(c)
  }, [])

  useEffect(() => {
    if (!code) return
    const get = (id: string): Peer => {
      let p = peers.current.get(id)
      if (!p) {
        p = { id, color: COLORS[peers.current.size % COLORS.length], x: ARENA_W / 2, y: ARENA_H / 2, vx: 0, vy: 0, mode: 'none', rtt: -1, last: 0, lastSeq: -1, rx: 0, lost: 0, win: [] }
        peers.current.set(id, p)
      }
      return p
    }
    const map = peers.current
    const h = openKitchenHost(code)
    host.current = h
    h.onInput((id, vx, vy, seq) => {
      const p = get(id)
      const now = performance.now()
      // gaps in the sequence on the direct (unordered, no retransmit) channel are lost packets
      if (p.mode === 'rtc' && p.lastSeq >= 0 && seq - p.lastSeq > 1) p.lost += seq - p.lastSeq - 1
      p.lastSeq = seq; p.rx++; p.last = now; p.vx = vx; p.vy = vy; p.win.push(now)
    })
    h.onLink((id, mode) => {
      const p = get(id)
      p.mode = mode
      if (mode !== 'none') h.sendTo(id, { t: 'color', c: p.color })
    })
    h.onRtt((id, ms) => { get(id).rtt = ms })
    return () => { h.close(); host.current = null; map.clear() }
  }, [code])

  // simulation + drawing, one loop (this is the throwaway version of the real game loop)
  useEffect(() => {
    let raf = 0, prev = performance.now()
    const frame = (now: number) => {
      const dt = Math.min(0.1, (now - prev) / 1000); prev = now
      const cv = cvs.current, g = cv?.getContext('2d')
      peers.current.forEach(p => {
        const alive = now - p.last < DEADMAN_MS // no input for 500 ms: stop, never walk on by themselves
        const len = Math.hypot(p.vx, p.vy), k = len > 1 ? 1 / len : 1
        if (alive) {
          p.x = Math.max(0.4, Math.min(ARENA_W - 0.4, p.x + p.vx * k * SPEED * dt))
          p.y = Math.max(0.4, Math.min(ARENA_H - 0.4, p.y + p.vy * k * SPEED * dt))
        }
      })
      if (cv && g) {
        const s = cv.width / ARENA_W
        g.fillStyle = '#1b1d1a'; g.fillRect(0, 0, cv.width, cv.height)
        g.strokeStyle = '#2c2f2a'; g.lineWidth = 1
        for (let i = 1; i < ARENA_W; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, cv.height); g.stroke() }
        for (let j = 1; j < ARENA_H; j++) { g.beginPath(); g.moveTo(0, j * s); g.lineTo(cv.width, j * s); g.stroke() }
        peers.current.forEach(p => {
          const live = now - p.last < DEADMAN_MS
          g.globalAlpha = live ? 1 : 0.35
          g.fillStyle = p.color; g.beginPath(); g.arc(p.x * s, p.y * s, 0.4 * s, 0, Math.PI * 2); g.fill()
          g.globalAlpha = 1
          g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.textAlign = 'center'
          g.fillText(p.id.slice(-3), p.x * s, p.y * s - 0.55 * s)
        })
      }
      raf = requestAnimationFrame(frame)
    }
    raf = requestAnimationFrame(frame)
    return () => cancelAnimationFrame(raf)
  }, [])

  // numbers table, refreshed twice a second
  useEffect(() => {
    const t = setInterval(() => {
      const now = performance.now()
      setRows([...peers.current.values()].map(p => {
        p.win = p.win.filter(x => now - x < 1000)
        return { id: p.id, color: p.color, mode: p.mode, rtt: p.rtt, rate: p.win.length, age: p.last ? Math.round(now - p.last) : -1, lost: p.lost, rx: p.rx }
      }))
    }, 500)
    return () => clearInterval(t)
  }, [])

  const url = typeof location !== 'undefined' && code ? location.origin + '/party/kitchen-test?pad=' + code : ''
  return (
    <div style={{ minHeight: '100dvh', background: '#121310', color: '#f2f2ee', padding: 16, display: 'grid', gap: 16, gridTemplateColumns: 'minmax(0,1fr) 260px', alignItems: 'start' }}>
      <div>
        <canvas ref={cvs} width={ARENA_W * 60} height={ARENA_H * 60} style={{ width: '100%', borderRadius: 8, display: 'block' }} />
        <table style={{ width: '100%', marginTop: 12, borderCollapse: 'collapse', fontSize: 14 }}>
          <thead><tr style={{ textAlign: 'left', color: '#9a9d94' }}><th>ผู้เล่น</th><th>เส้นทาง</th><th>ดีเลย์ไปกลับ</th><th>ส่ง/วินาที</th><th>ไม่ได้รับข้อมูลมา</th><th>แพ็กที่หาย</th></tr></thead>
          <tbody>
            {rows.length === 0 && <tr><td colSpan={6} style={{ padding: '12px 0', color: '#9a9d94' }}>ยังไม่มีมือถือเข้าห้อง สแกน QR ทางขวา</td></tr>}
            {rows.map(r => (
              <tr key={r.id} style={{ borderTop: '1px solid #2c2f2a' }}>
                <td style={{ padding: '6px 0' }}><span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: 5, background: r.color, marginRight: 8 }} />{r.id.slice(-3)}</td>
                <td>{MODE_LABEL[r.mode]}</td>
                <td style={{ color: r.rtt < 0 ? '#9a9d94' : r.rtt <= 60 ? '#6fd08c' : '#f2c14e' }}>{r.rtt < 0 ? '-' : r.rtt + ' ms'}</td>
                <td>{r.rate}</td>
                <td>{r.age < 0 ? '-' : r.age + ' ms'}</td>
                <td>{r.rx ? r.lost + ' (' + Math.round(100 * r.lost / (r.rx + r.lost)) + '%)' : '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <aside style={{ background: '#1b1d1a', borderRadius: 8, padding: 16, display: 'grid', gap: 10, justifyItems: 'center', textAlign: 'center' }}>
        <b>ห้องทดสอบจอยครัว</b>
        {code && <div style={{ fontSize: 40, letterSpacing: 6, fontWeight: 700 }}>{code}</div>}
        {url && <QrCode text={url} size={200} label="QR เข้าห้องทดสอบจอย" />}
        <small style={{ color: '#9a9d94', wordBreak: 'break-all' }}>{url}</small>
        {!partyLive() && <small>ยังไม่ได้ตั้งค่า Supabase: ทำงานได้แค่ระหว่างแท็บในเบราว์เซอร์เดียวกัน</small>}
        <small style={{ color: '#9a9d94' }}>ผ่านเมื่อ: ตรง (WebRTC) ทุกเครื่อง ดีเลย์ไปกลับส่วนใหญ่ไม่เกิน 60 ms ปิดจอแล้วเปิดใหม่กลับเข้าเกมภายใน 5 วินาที</small>
      </aside>
    </div>
  )
}

/* ---------------- phone ---------------- */

const R = 64 // joystick radius in px

export function LabPad({ code }: { code: string }) {
  const [started, setStarted] = useState(false)
  const [hold, setHold] = useState('')
  const [kicked, setKicked] = useState(false)
  const [mode, setMode] = useState<LinkMode>('none')
  const [rtt, setRtt] = useState(-1)
  const [color, setColor] = useState('#444')
  const [flash, setFlash] = useState('')
  const [portrait, setPortrait] = useState(false)
  const [stick, setStick] = useState<{ ox: number; oy: number; x: number; y: number } | null>(null)
  const padRef = useRef<KitchenPad | null>(null)
  const stickId = useRef<number | null>(null)
  const wake = useRef<{ release: () => Promise<void> } | null>(null)

  const orient = () => setPortrait(window.innerHeight > window.innerWidth)
  useEffect(() => {
    orient()
    window.addEventListener('resize', orient)
    return () => window.removeEventListener('resize', orient)
  }, [])

  const askWake = async () => {
    try { wake.current = await (navigator as any).wakeLock?.request('screen') ?? null } catch {}
  }

  useEffect(() => {
    if (!started) return
    let id = ''
    try { id = sessionStorage.getItem('tk-kitchen-pad') ?? '' } catch {}
    if (!id) { id = 'p-' + Math.random().toString(36).slice(2, 5); try { sessionStorage.setItem('tk-kitchen-pad', id) } catch {} }
    const p = openKitchenPad(code, id)
    padRef.current = p
    p.onMode(setMode)
    p.onRtt(setRtt)
    p.onEvent(ev => {
      if (ev.t === 'color') setColor(String(ev.c))
      else if (ev.t === 'hold') setHold(String(ev.label))
      else if (ev.t === 'kicked') { setKicked(true); setStarted(false) } // closes the link via the effect cleanup
    })
    askWake()
    // the screen turning off or a tab switch drops the wake lock and may freeze timers: take it again on return
    const back = () => { if (document.visibilityState === 'visible') askWake() }
    document.addEventListener('visibilitychange', back)
    return () => { document.removeEventListener('visibilitychange', back); p.close(); padRef.current = null; wake.current?.release().catch(() => {}) }
  }, [started, code])

  const move = (e: React.PointerEvent) => {
    if (!stick || e.pointerId !== stickId.current) return
    let dx = e.clientX - stick.ox, dy = e.clientY - stick.oy
    const len = Math.hypot(dx, dy)
    if (len > R) { dx = dx / len * R; dy = dy / len * R }
    setStick({ ...stick, x: dx, y: dy })
    const m = Math.hypot(dx, dy) / R
    padRef.current?.setInput(m < 0.12 ? 0 : dx / R, m < 0.12 ? 0 : dy / R) // dead zone
  }
  const down = (e: React.PointerEvent) => {
    if (stickId.current !== null) return
    stickId.current = e.pointerId
    e.currentTarget.setPointerCapture(e.pointerId)
    setStick({ ox: e.clientX, oy: e.clientY, x: 0, y: 0 })
  }
  const up = (e: React.PointerEvent) => {
    if (e.pointerId !== stickId.current) return
    stickId.current = null
    setStick(null)
    padRef.current?.setInput(0, 0)
  }
  const press = (name: string, down2?: boolean) => {
    padRef.current?.sendEvent(down2 === undefined ? { t: name } : { t: name, down: down2 })
    setFlash(name); setTimeout(() => setFlash(''), 120)
  }

  const noSelect: React.CSSProperties = { touchAction: 'none', userSelect: 'none', WebkitUserSelect: 'none', WebkitTouchCallout: 'none' } as React.CSSProperties
  const base: React.CSSProperties = { position: 'fixed', inset: 0, background: started ? color : '#121310', color: '#fff', ...noSelect, overflow: 'hidden' }

  if (kicked) {
    return (
      <div style={{ ...base, display: 'grid', placeItems: 'center', textAlign: 'center', padding: 24 }}>
        <div style={{ display: 'grid', gap: 16 }}>
          <b style={{ fontSize: 20 }}>จอกลางนำคุณออกจากห้องแล้ว</b>
          <button onClick={() => { setKicked(false); setHold(''); setColor('#444'); setStarted(true) }} style={{ fontSize: 20, padding: '16px 32px', borderRadius: 12, border: 0, background: '#f2f2ee', color: '#121310' }}>เข้าห้องอีกครั้ง</button>
        </div>
      </div>
    )
  }
  if (!started) {
    return (
      <div style={{ ...base, display: 'grid', placeItems: 'center', textAlign: 'center', padding: 24 }}>
        <div style={{ display: 'grid', gap: 16 }}>
          <b style={{ fontSize: 20 }}>จอย ห้อง {code}</b>
          <small style={{ color: '#9a9d94' }}>หมุนโทรศัพท์เป็นแนวนอนก่อนเริ่ม</small>
          <button onClick={() => setStarted(true)} style={{ fontSize: 20, padding: '16px 32px', borderRadius: 12, border: 0, background: '#f2f2ee', color: '#121310' }}>แตะเพื่อเริ่ม</button>
        </div>
      </div>
    )
  }
  return (
    <div style={base}>
      <div onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: '55%', ...noSelect }} />
      {stick && (
        <div style={{ position: 'fixed', left: stick.ox - R, top: stick.oy - R, width: R * 2, height: R * 2, borderRadius: R, border: '2px solid rgba(255,255,255,.6)', pointerEvents: 'none' }}>
          <div style={{ position: 'absolute', left: R - 26 + stick.x, top: R - 26 + stick.y, width: 52, height: 52, borderRadius: 26, background: 'rgba(255,255,255,.85)' }} />
        </div>
      )}
      {!stick && <div style={{ position: 'absolute', left: 'calc(8% + env(safe-area-inset-left))', bottom: '14%', color: 'rgba(255,255,255,.7)', pointerEvents: 'none' }}>แตะค้างฝั่งซ้ายเพื่อเดิน</div>}
      <button onPointerDown={() => press('grab')} style={{ ...noSelect, position: 'absolute', right: 'calc(26% + env(safe-area-inset-right))', bottom: '14%', width: 110, height: 110, borderRadius: 55, border: '3px solid #fff', background: flash === 'grab' ? '#fff' : 'rgba(0,0,0,.25)', color: flash === 'grab' ? '#121310' : '#fff', fontSize: 18 }}>หยิบ/วาง</button>
      <button onPointerDown={() => press('act', true)} onPointerUp={() => press('act', false)} onPointerCancel={() => press('act', false)} style={{ ...noSelect, position: 'absolute', right: 'calc(6% + env(safe-area-inset-right))', bottom: '28%', width: 110, height: 110, borderRadius: 55, border: '3px solid #fff', background: flash === 'act' ? '#fff' : 'rgba(0,0,0,.25)', color: flash === 'act' ? '#121310' : '#fff', fontSize: 18 }}>ทำ</button>
      <div style={{ position: 'absolute', top: 10, left: 0, right: 0, textAlign: 'center', fontSize: 14, textShadow: '0 1px 3px rgba(0,0,0,.6)', pointerEvents: 'none' }}>
        {MODE_LABEL[mode]}{rtt >= 0 ? ' · ' + rtt + ' ms' : ''}
        {hold && <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{hold}</div>}
      </div>
      {portrait && <div style={{ position: 'absolute', inset: 0, background: 'rgba(18,19,16,.92)', display: 'grid', placeItems: 'center', textAlign: 'center', fontSize: 20 }}>หมุนโทรศัพท์เป็นแนวนอน</div>}
    </div>
  )
}
