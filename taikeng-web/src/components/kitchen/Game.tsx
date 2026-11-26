'use client'
// Shared screen of the kitchen game: lobby (QR), the 3D scene, HUD and the day loop.
// Phones are joysticks (LabPad). WASD + Space + E on this keyboard plays one extra cook, handy for testing alone.
import { useEffect, useRef, useState } from 'react'
import { newRoomCode } from '@/lib/bg/net'
import { openKitchenHost, type KitchenHost } from '@/lib/kitchen/rtc'
import { newGame, addPlayer, setInput, padEvent, startDay, advance, step, itemLabel, goalFor, MAX_STRIKES, type Game } from '@/lib/kitchen/sim'
import { createScene } from '@/lib/kitchen/scene'
import { QrCode } from '@/components/party/QrCode'
import { Icon } from '@/components/Icon'
import { partyLive } from '@/lib/party'

const COLORS = ['#e63946', '#2a9d8f', '#f4a261', '#6a4c93', '#118ab2', '#ef476f']
const mmss = (s: number) => { const t = Math.max(0, Math.ceil(s)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0') }

type Hud = { phase: Game['phase']; day: number; time: number; earned: number; strikes: number; reason: string; players: { id: string; name: string; color: string; hold: string }[] }
const snap = (g: Game): Hud => ({
  phase: g.phase, day: g.day, time: g.timeLeft, earned: g.earned, strikes: g.strikes, reason: g.reason,
  players: [...g.players.values()].map(p => ({ id: p.id, name: p.name, color: p.color, hold: itemLabel(p.hold) })),
})

export function KitchenGame() {
  const [code, setCode] = useState('')
  const [hud, setHud] = useState<Hud | null>(null)
  const mount = useRef<HTMLDivElement>(null)
  const g = useRef<Game>(newGame())
  const host = useRef<KitchenHost | null>(null)
  const kicked = useRef(new Map<string, number>())
  // player management: rename, change colour, take out someone who joined by mistake (they can join again any time)
  const remove = (id: string) => {
    if (id !== 'kb') { kicked.current.set(id, Date.now()); host.current?.sendTo(id, { t: 'kicked' }) }
    g.current.players.delete(id)
    setHud(snap(g.current))
  }
  const rename = (id: string, name: string) => {
    const p = g.current.players.get(id)
    if (p) { p.name = name.slice(0, 16); setHud(snap(g.current)) }
  }
  const recolor = (id: string) => { // next colour nobody else is wearing
    const p = g.current.players.get(id)
    if (!p) return
    const used = new Set([...g.current.players.values()].filter(x => x !== p).map(x => x.color))
    const i = COLORS.indexOf(p.color)
    p.color = [...COLORS.slice(i + 1), ...COLORS.slice(0, i + 1)].find(c => !used.has(c)) ?? p.color
    host.current?.sendTo(id, { t: 'color', c: p.color })
    setHud(snap(g.current))
  }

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
    const join = (id: string) => {
      // just removed: ignore the last packets the phone sent before it saw the removed screen; after that it may join again
      if (Date.now() - (kicked.current.get(id) ?? 0) < 3000) return null
      const used = new Set([...game.players.values()].map(p => p.color))
      return addPlayer(game, id, COLORS.find(c => !used.has(c)) ?? COLORS[game.players.size % COLORS.length])
    }
    const h = openKitchenHost(code)
    host.current = h
    h.onInput((id, vx, vy) => { if (join(id)) setInput(game, id, vx, vy) })
    h.onEvent((id, ev) => {
      if (!join(id)) return
      if (ev.t === 'grab' && (game.phase === 'summary' || game.phase === 'over')) advance(game) // any phone can continue
      else padEvent(game, id, ev)
    })
    h.onLink((id, mode) => { const p = join(id); if (p && mode !== 'none') h.sendTo(id, { t: 'color', c: p.color }) })

    // keyboard player for testing without a phone
    // e.code is the physical key, so it works whatever layout is active (with Thai input, W types 'ไ' in e.key)
    const MOVE: Record<string, [number, number]> = {
      KeyW: [0, -1], KeyS: [0, 1], KeyA: [-1, 0], KeyD: [1, 0],
      ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0],
    }
    const keys = new Set<string>()
    const kbAxis = () => {
      let x = 0, y = 0
      keys.forEach(c => { x += MOVE[c][0]; y += MOVE[c][1] })
      setInput(game, 'kb', Math.sign(x), Math.sign(y))
    }
    const down = (e: KeyboardEvent) => {
      const c = e.code
      if (c === 'Enter' || c === 'NumpadEnter') { if (game.phase === 'lobby') startDay(game); else advance(game); return }
      if (!(c in MOVE) && c !== 'Space' && c !== 'KeyE') return
      e.preventDefault() // no page scrolling, and Space must not also press a focused button
      if (e.repeat) return
      join('kb')
      if (c === 'Space') padEvent(game, 'kb', { t: 'grab' })
      else if (c === 'KeyE') padEvent(game, 'kb', { t: 'act', down: true })
      else keys.add(c)
      kbAxis()
    }
    const up = (e: KeyboardEvent) => {
      if (e.code === 'KeyE') padEvent(game, 'kb', { t: 'act', down: false })
      else keys.delete(e.code)
      kbAxis()
    }
    // switching window while a key is held never sends keyup: let go of everything so the cook does not keep walking
    const release = () => { keys.clear(); padEvent(game, 'kb', { t: 'act', down: false }); kbAxis() }
    window.addEventListener('keydown', down); window.addEventListener('keyup', up); window.addEventListener('blur', release)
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
      window.removeEventListener('keydown', down); window.removeEventListener('keyup', up); window.removeEventListener('blur', release)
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
              {p.name}: {p.hold}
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
            <PlayerList players={hud.players} rename={rename} recolor={recolor} remove={remove} />
            <button style={btn} onClick={() => startDay(g.current)}>เริ่มวันที่ 1 (Enter)</button>
            <small style={{ color: '#9a9d94' }}>ลองเล่นด้วยคีย์บอร์ด: W A S D หรือลูกศร เดิน, Space หยิบ/วาง, ค้าง E ทำ (หั่น/ล้าง)</small>
          </div>
        </div>
      )}
      {hud && (hud.phase === 'summary' || hud.phase === 'over') && (
        <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', background: 'rgba(0,0,0,.5)' }}>
          <div style={{ ...panel, display: 'grid', gap: 12, justifyItems: 'center', textAlign: 'center' }}>
            <b style={{ fontSize: 24 }}>{hud.phase === 'summary' ? 'จบวันที่ ' + hud.day + ' ผ่านเป้า' : 'จบเกม'}</b>
            <div>{hud.reason}</div>
            <div>ทำเงินได้ {hud.earned} จากเป้า {goalFor(hud.day)} · ลูกค้าโกรธ {hud.strikes}</div>
            <PlayerList players={hud.players} rename={rename} recolor={recolor} remove={remove} />
            <button style={btn} onClick={() => advance(g.current)}>{hud.phase === 'summary' ? 'วันถัดไป' : 'เริ่มใหม่'} (Enter หรือกดหยิบ/วางบนมือถือ)</button>
          </div>
        </div>
      )}
    </div>
  )
}

function PlayerList({ players, rename, recolor, remove }: { players: Hud['players']; rename: (id: string, n: string) => void; recolor: (id: string) => void; remove: (id: string) => void }) {
  if (!players.length) return null
  return (
    <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 6, width: '100%' }}>
      {players.map(p => (
        <li key={p.id} style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(255,255,255,.06)', borderRadius: 8, padding: '6px 8px' }}>
          <button onClick={() => recolor(p.id)} aria-label={'เปลี่ยนสีของ ' + p.name} title="เปลี่ยนสี" style={{ width: 22, height: 22, borderRadius: 11, border: '2px solid #fff', background: p.color, cursor: 'pointer', flex: 'none' }} />
          <input value={p.name} onChange={e => rename(p.id, e.target.value)} onKeyDown={e => e.stopPropagation()} aria-label="ชื่อผู้เล่น" maxLength={16}
            style={{ flex: 1, minWidth: 0, background: 'transparent', border: 0, borderBottom: '1px solid rgba(255,255,255,.25)', color: 'inherit', font: 'inherit', padding: '2px 0' }} />
          <button onClick={() => remove(p.id)} aria-label={'เอา ' + p.name + ' ออก'} style={{ display: 'flex', alignItems: 'center', gap: 4, border: 0, borderRadius: 6, padding: '4px 10px', background: '#3a2a2a', color: '#f2c1c1', cursor: 'pointer', flex: 'none' }}>
            <Icon name="x" size={14} />เอาออก
          </button>
        </li>
      ))}
    </ul>
  )
}
