'use client'
// Shared screen of the kitchen game: lobby (QR), the 3D scene, HUD and the day loop.
// Phones are joysticks (LabPad). WASD + Space + E on this keyboard plays one extra cook, handy for testing alone.
import { useEffect, useRef, useState } from 'react'
import { newRoomCode } from '@/lib/bg/net'
import { openKitchenHost, type KitchenHost } from '@/lib/kitchen/rtc'
import { newGame, addPlayer, setInput, padEvent, startDay, advance, step, itemLabel, goalFor, MAX_STRIKES, type Game } from '@/lib/kitchen/sim'
import { createScene } from '@/lib/kitchen/scene'
import { QrCode } from '@/components/party/QrCode'
import { partyLive } from '@/lib/party'

const COLORS = ['#e63946', '#2a9d8f', '#f4a261', '#6a4c93', '#118ab2', '#ef476f']
const mmss = (s: number) => { const t = Math.max(0, Math.ceil(s)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0') }

type Hud = { phase: Game['phase']; day: number; time: number; earned: number; strikes: number; reason: string; players: { id: string; color: string; hold: string }[] }
const snap = (g: Game): Hud => ({
  phase: g.phase, day: g.day, time: g.timeLeft, earned: g.earned, strikes: g.strikes, reason: g.reason,
  players: [...g.players.values()].map(p => ({ id: p.id, color: p.color, hold: itemLabel(p.hold) })),
})

export function KitchenGame() {
  const [code, setCode] = useState('')
  const [hud, setHud] = useState<Hud | null>(null)
  const mount = useRef<HTMLDivElement>(null)
  const g = useRef<Game>(newGame())
  const host = useRef<KitchenHost | null>(null)

  useEffect(() => {
    let c = ''
    try { c = sessionStorage.getItem('tk-kitchen-game') ?? '' } catch {}
    if (!c) { c = newRoomCode(); try { sessionStorage.setItem('tk-kitchen-game', c) } catch {} }
    setCode(c)
  }, [])

  useEffect(() => {
    if (!code || !mount.current) return
    const game = g.current
    // dev only: lets a browser test read the state and advance time itself (a hidden pane only gets ~1 frame/s)
    if (process.env.NODE_ENV !== 'production') Object.assign(window, { __kitchen: game, __kitchenStep: (dt: number) => step(game, dt) })
    const join = (id: string) => addPlayer(game, id, COLORS[game.players.size % COLORS.length])
    const h = openKitchenHost(code)
    host.current = h
    h.onInput((id, vx, vy) => { join(id); setInput(game, id, vx, vy) })
    h.onEvent((id, ev) => {
      join(id)
      if (ev.t === 'grab' && (game.phase === 'summary' || game.phase === 'over')) advance(game) // any phone can continue
      else padEvent(game, id, ev)
    })
    h.onLink((id, mode) => { const p = join(id); if (mode !== 'none') h.sendTo(id, { t: 'color', c: p.color }) })

    // keyboard player for testing without a phone
    const keys = new Set<string>()
    const kbAxis = () => {
      setInput(game, 'kb', (keys.has('d') ? 1 : 0) - (keys.has('a') ? 1 : 0), (keys.has('s') ? 1 : 0) - (keys.has('w') ? 1 : 0))
    }
    const down = (e: KeyboardEvent) => {
      const k = e.key.toLowerCase()
      if (k === 'enter') { if (game.phase === 'lobby') startDay(game); else advance(game); return }
      if (!'wasd e'.includes(k) || k.length !== 1 || e.repeat) return
      e.preventDefault()
      join('kb')
      if (k === ' ') padEvent(game, 'kb', { t: 'grab' })
      else if (k === 'e') padEvent(game, 'kb', { t: 'act', down: true })
      else keys.add(k)
      kbAxis()
    }
    const up = (e: KeyboardEvent) => {
      const k = e.key.toLowerCase()
      if (k === 'e') padEvent(game, 'kb', { t: 'act', down: false })
      else keys.delete(k)
      kbAxis()
    }
    window.addEventListener('keydown', down); window.addEventListener('keyup', up)
    const keep = setInterval(kbAxis, 200) // the sim stops a player whose input is older than 500 ms

    const scene = createScene(mount.current, game)
    let raf = 0, prev = performance.now()
    const sent = new Map<string, string>()
    const frame = (now: number) => {
      const dt = Math.min(0.05, (now - prev) / 1000); prev = now
      step(game, dt)
      scene.render(dt)
      game.players.forEach(p => { // tell each phone what it is holding, only when it changes
        const l = itemLabel(p.hold)
        if (sent.get(p.id) !== l) { sent.set(p.id, l); if (p.id !== 'kb') h.sendTo(p.id, { t: 'hold', label: l }) }
      })
      raf = requestAnimationFrame(frame)
    }
    raf = requestAnimationFrame(frame)
    const hudTimer = setInterval(() => setHud(snap(game)), 250)
    setHud(snap(game))
    return () => {
      cancelAnimationFrame(raf); clearInterval(hudTimer); clearInterval(keep)
      window.removeEventListener('keydown', down); window.removeEventListener('keyup', up)
      scene.dispose(); h.close(); host.current = null
    }
  }, [code])

  const url = typeof location !== 'undefined' && code ? location.origin + '/party/kitchen?pad=' + code : ''
  const panel: React.CSSProperties = { background: 'rgba(18,19,16,.88)', color: '#f2f2ee', borderRadius: 12, padding: 20 }
  const btn: React.CSSProperties = { fontSize: 18, padding: '12px 28px', borderRadius: 10, border: 0, background: '#f2f2ee', color: '#121310', cursor: 'pointer' }
  return (
    <div style={{ position: 'fixed', inset: 0, background: '#121310', color: '#f2f2ee' }}>
      <div ref={mount} style={{ position: 'absolute', inset: 0 }} />
      {hud && hud.phase !== 'lobby' && (
        <div style={{ position: 'absolute', top: 12, left: 12, right: 12, display: 'flex', gap: 12, flexWrap: 'wrap', pointerEvents: 'none' }}>
          <div style={{ ...panel, padding: '8px 16px' }}>วันที่ {hud.day}</div>
          <div style={{ ...panel, padding: '8px 16px' }}>เวลา {mmss(hud.time)}</div>
          <div style={{ ...panel, padding: '8px 16px' }}>เงินวันนี้ {hud.earned} / เป้า {goalFor(hud.day)}</div>
          <div style={{ ...panel, padding: '8px 16px' }}>ลูกค้าโกรธ {hud.strikes} / {MAX_STRIKES}</div>
        </div>
      )}
      {hud && hud.players.length > 0 && (
        <div style={{ position: 'absolute', bottom: 12, left: 12, display: 'flex', gap: 10, flexWrap: 'wrap', pointerEvents: 'none' }}>
          {hud.players.map(p => (
            <div key={p.id} style={{ ...panel, padding: '6px 12px', borderLeft: '8px solid ' + p.color, fontSize: 14 }}>
              {p.id === 'kb' ? 'คีย์บอร์ด' : 'ผู้เล่น ' + p.id.slice(-3)}: {p.hold}
            </div>
          ))}
        </div>
      )}
      {hud?.phase === 'lobby' && (
        <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', pointerEvents: 'none' }}>
          <div style={{ ...panel, display: 'grid', gap: 12, justifyItems: 'center', textAlign: 'center', maxWidth: 420, pointerEvents: 'auto' }}>
            <b style={{ fontSize: 22 }}>เกมครัว</b>
            <div style={{ fontSize: 40, letterSpacing: 6, fontWeight: 700 }}>{code}</div>
            {url && <QrCode text={url} size={200} label="QR เข้าห้องเกมครัว" />}
            <small style={{ color: '#9a9d94', wordBreak: 'break-all' }}>{url}</small>
            {!partyLive() && <small>ยังไม่ได้ตั้งค่า Supabase: เล่นได้แค่ระหว่างแท็บในเบราว์เซอร์เดียวกัน</small>}
            <div>ผู้เล่นในห้อง: {hud.players.length} คน (เดินลองได้เลยก่อนเริ่ม)</div>
            <button style={btn} onClick={() => startDay(g.current)}>เริ่มวันที่ 1 (Enter)</button>
            <small style={{ color: '#9a9d94' }}>ลองเล่นด้วยคีย์บอร์ด: W A S D เดิน, Space หยิบ/วาง, ค้าง E ทำ (หั่น/ล้าง)</small>
          </div>
        </div>
      )}
      {hud && (hud.phase === 'summary' || hud.phase === 'over') && (
        <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', background: 'rgba(0,0,0,.5)' }}>
          <div style={{ ...panel, display: 'grid', gap: 12, justifyItems: 'center', textAlign: 'center' }}>
            <b style={{ fontSize: 24 }}>{hud.phase === 'summary' ? 'จบวันที่ ' + hud.day + ' ผ่านเป้า' : 'จบเกม'}</b>
            <div>{hud.reason}</div>
            <div>ทำเงินได้ {hud.earned} จากเป้า {goalFor(hud.day)} · ลูกค้าโกรธ {hud.strikes}</div>
            <button style={btn} onClick={() => advance(g.current)}>{hud.phase === 'summary' ? 'วันถัดไป' : 'เริ่มใหม่'} (Enter หรือกดหยิบ/วางบนมือถือ)</button>
          </div>
        </div>
      )}
    </div>
  )
}
