'use client'
// The shared screen: owns the room, the player list and the game state, and broadcasts views.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import Link from 'next/link'
import { Icon } from '../Icon'
import { QrCode } from '../party/QrCode'
import { openNet, newRoomCode, type Net } from '@/lib/bg/net'
import { derive, exportPair, genKeys, importPair, seal, cryptoOk, type Box } from '@/lib/bg/crypto'
import { HOST, type Ctx, type P } from '@/lib/bg/types'
import { loadCards } from '@/lib/chayen'
import { GAMES, gameById } from './registry'
import { Ui } from './ui'

const SAVE = 'tk-bg-host'
const MAX_PLAYERS = 10

type Saved = {
  at: number
  code: string
  players: P[]
  kicked: string[]
  pubs: Record<string, JsonWebKey | null>
  gameId: string
  opts: Record<string, Record<string, any>>
  game: null | { id: string; ids: string[]; s: any }
  keys: { pub: JsonWebKey; priv: JsonWebKey } | null
}

function fresh(): Saved {
  return { at: Date.now(), code: newRoomCode(), players: [], kicked: [], pubs: {}, gameId: GAMES[0].logic.id, opts: {}, game: null, keys: null }
}

let wordsCache: Promise<string[]> | null = null
function loadWords() {
  wordsCache ??= loadCards()
    .then(cards => [...new Set(cards.filter(c => c[1] !== 'h' && c[0].length <= 12 && !/\s/.test(c[0])).map(c => c[0]))])
    .catch(() => { wordsCache = null; return [] as string[] })
  return wordsCache
}

function defOpts(gameId: string, n: number) {
  const g = gameById(gameId)
  const o: Record<string, any> = {}
  for (const d of g?.logic.options ?? []) o[d.key] = typeof d.def === 'function' ? d.def(n) : d.def
  return o
}

export function Host({ game: wantGame }: { game?: string } = {}) {
  const [, render] = useState(0)
  const st = useRef<Saved | null>(null)
  const net = useRef<Net | null>(null)
  const keys = useRef<CryptoKeyPair | null>(null)
  const hostPub = useRef<JsonWebKey | null>(null)
  const derived = useRef(new Map<string, { jwk: string; key: CryptoKey | null }>())
  const [online, setOnline] = useState<Set<string>>(new Set())
  const [live, setLive] = useState(true)
  const [confirmEnd, setConfirmEnd] = useState(false)
  const [err, setErr] = useState('')
  const [local, setLocal] = useState('')
  const sendTimer = useRef<any>(null)

  const ctxOf = useCallback((s: Saved): Ctx => {
    const ids = s.game?.ids ?? s.players.map(p => p.id)
    return { now: Date.now(), players: ids.map(id => s.players.find(p => p.id === id) ?? { id, name: '?' }), rnd: Math.random }
  }, [])

  const keyFor = useCallback(async (pid: string) => {
    const s = st.current!
    const jwk = s.pubs[pid]
    const sig = JSON.stringify(jwk ?? null)
    const hit = derived.current.get(pid)
    if (hit && hit.jwk === sig) return hit.key
    const key = await derive(keys.current, jwk)
    derived.current.set(pid, { jwk: sig, key })
    return key
  }, [])

  const broadcast = useCallback(async () => {
    const s = st.current
    if (!s || !net.current) return
    const ctx = ctxOf(s)
    let game: any = null
    const priv: Record<string, Box> = {}
    const mod = s.game ? gameById(s.game.id) : null
    if (s.game && mod) {
      // games like codenames let a device join mid-game (e.g. the spymaster screen reconnecting)
      const pids = mod.anyJoin ? [...new Set([...s.game.ids, ...s.players.map(p => p.id)])] : s.game.ids
      game = { id: s.game.id, ids: pids, pub: mod.logic.pub(s.game.s, ctx) }
      await Promise.all(pids.map(async pid => { priv[pid] = await seal(await keyFor(pid), mod.logic.priv(s.game!.s, pid, ctx)) }))
    }
    net.current.send('state', {
      v: 1, now: Date.now(), hostPub: hostPub.current,
      lobby: { players: s.players, kicked: s.kicked, gameId: s.gameId },
      game, priv,
    })
  }, [ctxOf, keyFor])

  const commit = useCallback((mut?: (s: Saved) => void) => {
    const s = st.current!
    mut?.(s)
    s.at = Date.now()
    try { localStorage.setItem(SAVE, JSON.stringify(s)) } catch {}
    render(x => x + 1)
    clearTimeout(sendTimer.current)
    sendTimer.current = setTimeout(broadcast, 30)
  }, [broadcast])

  const runAct = useCallback((by: string, a: any): string | void => {
    const s = st.current!
    if (!s.game) return 'ยังไม่ได้เริ่มเกม'
    const mod = gameById(s.game.id)
    if (!mod) return
    if (by !== HOST && !s.game.ids.includes(by)) return 'คุณไม่ได้อยู่ในเกมนี้'
    const next = structuredClone(s.game.s)
    const e = mod.logic.act(next, by, a, ctxOf(s))
    if (typeof e === 'string') return e
    commit(x => { x.game!.s = next })
  }, [commit, ctxOf])

  // boot: restore the room (if recent) and open the channel
  useEffect(() => {
    let saved: Saved | null = null
    try { saved = JSON.parse(localStorage.getItem(SAVE) ?? 'null') } catch {}
    if (!saved || Date.now() - saved.at > 12 * 3600e3 || !saved.code) saved = fresh()
    // a saved room may point at a game that was removed (or is not playable yet): fall back to the first game
    if (saved.game && !gameById(saved.game.id)) saved.game = null
    if ((!gameById(saved.gameId) || gameById(saved.gameId)?.soon) && !saved.game) saved.gameId = GAMES[0].logic.id
    st.current = saved
    let closed = false
    ;(async () => {
      keys.current = (await importPair(saved!.keys)) ?? (await genKeys())
      const pair = await exportPair(keys.current)
      hostPub.current = pair?.pub ?? null
      st.current!.keys = pair
      if (closed) return
      const n = openNet(saved!.code, HOST)
      net.current = n
      setLive(n.live)
      n.onPresence(ids => setOnline(new Set(ids)))
      n.on('_ready', () => broadcast())
      n.on('hello', () => broadcast())
      n.on('join', (m: { id: string; name: string; pub: JsonWebKey | null; again?: boolean }) => {
        const s = st.current!
        if (!m?.id) return
        // a removed phone may come back only when its player asks to (button on the phone)
        if (s.kicked.includes(m.id)) {
          if (!m.again) return
          s.kicked = s.kicked.filter(k => k !== m.id)
        }
        const name = String(m.name ?? '').trim().slice(0, 16) || 'ผู้เล่น'
        const known = s.players.find(p => p.id === m.id)
        if (!known && s.players.length >= MAX_PLAYERS) { n.send('err', { to: m.id, msg: 'ห้องเต็มแล้ว (สูงสุด ' + MAX_PLAYERS + ' คน)' }); return }
        commit(x => {
          if (known) known.name = name
          else x.players.push({ id: m.id, name })
          x.pubs[m.id] = m.pub ?? null
        })
      })
      // test table: drop a simulated phone (only in the lobby, so a running game keeps its players)
      n.on('leave', (m: { id: string }) => {
        const s = st.current!
        if (!m?.id || s.game) return
        commit(x => { x.players = x.players.filter(p => p.id !== m.id); delete x.pubs[m.id] })
      })
      n.on('act', (m: { id: string; a: any }) => {
        const e = runAct(m.id, m.a)
        if (typeof e === 'string') n.send('err', { to: m.id, msg: e })
      })
      commit()
    })()
    const hb = setInterval(() => broadcast(), 4000)
    return () => { closed = true; clearInterval(hb); net.current?.close() }
  }, [broadcast, commit, runAct])

  // game chosen on the party page (?game=id); also applied when a running game ends
  const running = !!st.current?.game
  useEffect(() => {
    const want = gameById(wantGame)
    const cur = st.current
    if (cur && want && !want.soon && !cur.game && cur.gameId !== want.logic.id) commit(x => { x.gameId = want.logic.id })
  }, [wantGame, commit, running])

  // timers inside games
  useEffect(() => {
    const t = setInterval(() => {
      const s = st.current
      if (!s?.game) return
      const mod = gameById(s.game.id)
      if (!mod?.logic.tick) return
      const next = structuredClone(s.game.s)
      if (mod.logic.tick(next, ctxOf(s))) commit(x => { x.game!.s = next })
    }, 500)
    return () => clearInterval(t)
  }, [commit, ctxOf])

  const s = st.current
  const ui = useMemo(() => ({ players: s?.players ?? [], offset: 0, myId: '', online }), [s?.players, online, s?.at]) // eslint-disable-line react-hooks/exhaustive-deps

  if (!s) return <div className="party-center"><div className="spinner" /></div>

  const mod = gameById(s.gameId)!
  const n = s.players.length
  const opts = { ...defOpts(s.gameId, n), ...(s.opts[s.gameId] ?? {}) }
  const problem =
    mod.soon ? 'เกมนี้ยังไม่เปิดให้เล่น' :
    n < mod.logic.min ? `ต้องมีผู้เล่นอย่างน้อย ${mod.logic.min} คน` :
    n > mod.logic.max ? `เกมนี้เล่นได้สูงสุด ${mod.logic.max} คน` :
    mod.logic.check?.(n, opts) ?? null
  const joinUrl = (typeof location !== 'undefined' ? location.origin : '') + '/party/join?room=' + s.code

  const start = async () => {
    setErr('')
    try {
      const words = mod.needsWords ? await loadWords() : []
      const ctx: Ctx = { now: Date.now(), players: s.players, rnd: Math.random }
      const gs = mod.logic.setup(s.players, opts, { words }, ctx)
      commit(x => { x.game = { id: x.gameId, ids: x.players.map(p => p.id), s: gs } })
    } catch (e: any) { setErr(e?.message ?? 'เริ่มเกมไม่สำเร็จ') }
  }
  const addLocal = () => {
    const name = local.trim().slice(0, 16)
    if (!name || n >= MAX_PLAYERS) return
    commit(x => { x.players.push({ id: 'l' + Math.random().toString(36).slice(2, 9), name }); })
    setLocal('')
  }

  /* ---------- in game ---------- */
  if (s.game) {
    const gm = gameById(s.game.id)!
    const ctx = ctxOf(s)
    const pub = gm.logic.pub(s.game.s, ctx)
    const ended = s.game.s?.phase === 'end'
    return (
      <Ui.Provider value={ui}>
        <div className="party-screen bg-screen">
          <header className="party-bar">
            <span className="ic-tile" style={{ background: 'var(--accent)' }}><Icon name={gm.logic.icon} size={22} /></span>
            <div className="grow"><b className="party-bar-title">{gm.logic.title}</b></div>
            {confirmEnd ? (
              <>
                <span className="small">จบเกมนี้แล้วกลับห้องรอ?</span>
                <button className="btn btn-sec" onClick={() => { setConfirmEnd(false); commit(x => { x.game = null }) }}>จบเกม</button>
                <button className="btn btn-ghost" onClick={() => setConfirmEnd(false)}>ไม่</button>
              </>
            ) : (
              <button className="btn btn-ghost" onClick={() => setConfirmEnd(true)}><Icon name="x" size={16} />ห้องรอ</button>
            )}
            <span className="party-room">ห้อง <b className="mono">{s.code}</b></span>
          </header>
          <main className="party-main"><gm.Screen g={pub} host={a => { const e = runAct(HOST, a); if (e) setErr(e) }} /></main>
          {ended && (
            <div className="bg-endbar">
              <b className="grow">จบเกมแล้ว เล่นต่อเลยไหม</b>
              <button className="btn btn-pri btn-lg" onClick={start}><Icon name="replay" size={18} />เล่นอีกครั้ง</button>
              <button className="btn btn-sec btn-lg" onClick={() => commit(x => { x.game = null })}><Icon name="users" size={18} />กลับห้องรอ</button>
              <Link className="btn btn-sec btn-lg" href="/party" onClick={() => commit(x => { x.game = null })}><Icon name="game" size={18} />เลือกเกมอื่น</Link>
            </div>
          )}
          {err && <div className="bg-toast" onClick={() => setErr('')}>{err}</div>}
        </div>
      </Ui.Provider>
    )
  }

  /* ---------- lobby ---------- */
  return (
    <Ui.Provider value={ui}>
      <div className="party-screen bg-screen">
        <header className="party-bar">
          <Link href="/party" className="icon-btn" aria-label="กลับ"><Icon name="back" size={18} /></Link>
          <div className="grow"><b className="party-bar-title">บอร์ดเกม · ห้องรอ</b></div>
          <button className="btn btn-ghost" onClick={() => { if (confirm('สร้างห้องใหม่? ผู้เล่นต้องสแกนเข้าใหม่')) { localStorage.removeItem(SAVE); location.reload() } }}>ห้องใหม่</button>
          <span className="party-room">ห้อง <b className="mono">{s.code}</b></span>
        </header>
        <main className="party-main bg-lobby">
          <section className="bg-join card">
            <QrCode text={joinUrl} size={200} label={'QR เข้าห้อง ' + s.code} />
            <p className="party-code">{s.code}</p>
            <p className="small party-url">{joinUrl}</p>
            {!live && <p className="note warn"><Icon name="alert" size={16} />โหมดทดสอบ: ใช้ได้เฉพาะแท็บในเบราว์เซอร์นี้</p>}
            {!cryptoOk() && <p className="note warn"><Icon name="alert" size={16} />หน้านี้ไม่ได้เปิดผ่าน https ข้อมูลลับจะไม่ถูกเข้ารหัส</p>}
            <div className="bg-players">
              <div className="bg-sec-h"><b>ผู้เล่น {n}/{MAX_PLAYERS}</b>
                <span className="bg-row">
                <button className="btn btn-ghost" disabled={n === 0} onClick={() => { if (confirm('ล้างผู้เล่นทั้งหมด? มือถือที่ยังเปิดอยู่จะเข้ามาใหม่เอง')) commit(x => { x.players = []; x.kicked = []; x.pubs = {} }) }}><Icon name="delete" size={16} />ล้าง</button>
                <button className="btn btn-ghost" disabled={n < 2} onClick={() => commit(x => { x.players = x.players.map(v => [Math.random(), v] as const).sort((a, b) => a[0] - b[0]).map(v => v[1]) })}><Icon name="shuffle" size={16} />สลับที่นั่ง</button>
                </span>
              </div>
              {mod.joinNote ? <p className="note bg-joinnote"><Icon name="phone" size={16} />{mod.joinNote}</p>
                : n === 0 && <p className="muted small">สแกน QR หรือเปิดลิงก์ด้านบนบนมือถือ</p>}
              <ol className="bg-seat">
                {s.players.map(p => (
                  <li key={p.id} className={online.has(p.id) || p.id.startsWith('l') ? '' : 'off'}>
                    <span className="grow">{p.name}{p.id.startsWith('l') && <small className="muted"> · ไม่มีมือถือ</small>}</span>
                    <button className="icon-btn" aria-label={'นำ ' + p.name + ' ออก'} onClick={() => commit(x => { x.players = x.players.filter(v => v.id !== p.id); x.kicked.push(p.id) })}><Icon name="x" size={14} /></button>
                  </li>
                ))}
              </ol>
              <div className="bg-row">
                <input className="input grow" value={local} onChange={e => setLocal(e.target.value)} onKeyDown={e => e.key === 'Enter' && addLocal()} placeholder="เพิ่มชื่อคนที่ไม่ใช้มือถือ" maxLength={16} aria-label="เพิ่มชื่อผู้เล่น" />
                <button className="btn btn-sec" disabled={!local.trim() || n >= MAX_PLAYERS} onClick={addLocal}><Icon name="plus" size={16} />เพิ่ม</button>
              </div>
              <a className="btn btn-ghost" href={'/party/test?room=' + s.code} target="_blank" rel="noreferrer"><Icon name="phone" size={16} />เปิดโต๊ะทดสอบ (มือถือจำลองหลายเครื่อง)</a>
            </div>
          </section>

          <section className="bg-pickgame">
            <div className="card bg-detail">
              <div className="bg-detail-h">
                <h2 className="bg-detail-t"><span className="ic-tile"><Icon name={mod.logic.icon} size={26} /></span>{mod.logic.title}</h2>
                <Link href="/party" className="btn btn-ghost"><Icon name="game" size={16} />เปลี่ยนเกม</Link>
              </div>
              <p className="muted">{mod.logic.blurb}</p>
              <ul className="bg-howto">{mod.howto.map((h, i) => <li key={i}>{h}</li>)}</ul>
              {!!mod.logic.options?.length && (
                <div className="bg-opts">
                  {mod.logic.options.map(o => {
                    if (o.type === 'bool' && o.when && !o.when(n)) return null
                    const set = (v: any) => commit(x => { x.opts[x.gameId] = { ...(x.opts[x.gameId] ?? {}), [o.key]: v } })
                    return (
                      <label key={o.key} className="bg-opt">
                        <span className="grow">{o.label}{o.hint && <small className="muted"> · {o.hint}</small>}</span>
                        {o.type === 'bool' && <input type="checkbox" checked={!!opts[o.key]} onChange={e => set(e.target.checked)} />}
                        {o.type === 'num' && <input className="input bg-num" type="number" min={o.min} max={o.max} step={o.step ?? 1} value={opts[o.key]} onChange={e => set(Math.max(o.min, Math.min(o.max, Number(e.target.value) || o.min)))} />}
                        {o.type === 'pick' && (
                          <select className="input bg-num" value={opts[o.key]} onChange={e => set(e.target.value)}>
                            {o.choices.map(c => <option key={c.v} value={c.v}>{c.label}</option>)}
                          </select>
                        )}
                      </label>
                    )
                  })}
                </div>
              )}
              {problem && <p className="note warn"><Icon name="alert" size={16} />{problem}</p>}
              {err && <p className="note warn"><Icon name="alert" size={16} />{err}</p>}
              <button className="btn btn-pri btn-lg" disabled={!!problem} onClick={start}><Icon name="play" size={18} />เริ่มเกม</button>
            </div>
          </section>
        </main>
      </div>
    </Ui.Provider>
  )
}
