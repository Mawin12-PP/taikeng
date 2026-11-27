'use client'
// A player's phone: joins the room, decrypts its private view and sends actions to the host.
import { useEffect, useMemo, useRef, useState } from 'react'
import Link from 'next/link'
import { Icon } from '../Icon'
import { cleanCode, openNet, type Net } from '@/lib/bg/net'
import { derive, exportPub, genKeys, open, type Box } from '@/lib/bg/crypto'
import type { P } from '@/lib/bg/types'
import { gameById } from './registry'
import { Ui, Wait } from './ui'

type Msg = {
  v: 1
  now: number
  hostPub: JsonWebKey | null
  lobby: { players: P[]; kicked: string[]; gameId: string }
  game: null | { id: string; ids: string[]; pub: any; look?: boolean }
  priv: Record<string, Box>
}

const store = {
  get: (k: string) => { try { return localStorage.getItem(k) } catch { return null } },
  set: (k: string, v: string) => { try { localStorage.setItem(k, v) } catch {} },
}

export function Player({ room, seat, autoName }: { room: string; seat?: string; autoName?: string }) {
  const sfx = seat ? '-' + seat : ''
  const [code, setCode] = useState(cleanCode(room))
  const [joined, setJoined] = useState(cleanCode(room).length === 4 && !!(autoName || store.get('tk-bg-name' + sfx)) ? cleanCode(room) : '')
  const [name, setName] = useState(autoName || store.get('tk-bg-name' + sfx) || '')
  const [msg, setMsg] = useState<Msg | null>(null)
  const [me, setMe] = useState<any>(undefined)
  const [offset, setOffset] = useState(0)
  const [err, setErr] = useState('')
  const [online, setOnline] = useState<Set<string>>(new Set())
  const net = useRef<Net | null>(null)
  const idRef = useRef('')
  const rejoin = useRef<() => void>(() => {})

  if (!idRef.current && typeof window !== 'undefined') {
    let id = store.get('tk-bg-id' + sfx)
    if (!id) { id = 'p' + Math.random().toString(36).slice(2, 10); store.set('tk-bg-id' + sfx, id) }
    idRef.current = id
  }
  const myId = idRef.current

  useEffect(() => {
    if (!joined) return
    let closed = false
    let keys: CryptoKeyPair | null = null
    let pubJwk: JsonWebKey | null = null
    let hostSig = ''
    let aes: CryptoKey | null = null
    const n = openNet(joined, myId)
    net.current = n
    const join = (again = false) => n.send('join', { id: myId, name: store.get('tk-bg-name' + sfx) || name, pub: pubJwk, again })
    rejoin.current = () => join(true)
    ;(async () => {
      keys = await genKeys()
      pubJwk = await exportPub(keys)
      if (closed) return
      n.on('_ready', () => { join(); n.send('hello', null) })
      n.on('err', (m: { to: string; msg: string }) => { if (m?.to === myId) setErr(m.msg) })
      n.on('kitchen', (m: { to: string }) => { if (m?.to === myId) location.replace('/party/kitchen?pad=' + joined) }) // the code belongs to a kitchen game room
      n.on('state', async (m: Msg) => {
        if (m?.v !== 1) return
        setOffset(m.now - Date.now())
        if (m.lobby.kicked.includes(myId)) { setMsg(m); return }
        if (!m.lobby.players.some(p => p.id === myId)) join()
        const sig = JSON.stringify(m.hostPub)
        if (sig !== hostSig) { hostSig = sig; aes = await derive(keys, m.hostPub) }
        let mine: any = undefined
        if (m.game?.ids.includes(myId)) {
          try { mine = await open(aes, m.priv[myId]) } catch { join(); return }
        }
        setMsg(m)
        setMe(mine)
      })
      n.onPresence(ids => setOnline(new Set(ids)))
      join()
      n.send('hello', null)
    })()
    return () => { closed = true; n.close() }
  }, [joined]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!err) return
    const t = setTimeout(() => setErr(''), 3500)
    return () => clearTimeout(t)
  }, [err])

  const ui = useMemo(() => ({ players: msg?.lobby.players ?? [], offset, myId, online }), [msg?.lobby.players, offset, myId, online])

  if (!joined) {
    const go = () => {
      if (code.length !== 4 || !name.trim()) return
      store.set('tk-bg-name' + sfx, name.trim().slice(0, 16))
      setJoined(code)
    }
    return (
      <div className="party-center">
        <Icon name="phone" size={40} />
        <h1 className="h2">เข้าห้องบอร์ดเกม</h1>
        <input className="input party-code-in" value={code} onChange={e => setCode(cleanCode(e.target.value))} placeholder="ABCD" aria-label="รหัสห้อง" autoCapitalize="characters" autoComplete="off" />
        <input className="input" value={name} onChange={e => setName(e.target.value)} onKeyDown={e => e.key === 'Enter' && go()} placeholder="ชื่อของคุณ" aria-label="ชื่อ" maxLength={16} />
        <button className="btn btn-pri btn-lg" onClick={go} disabled={code.length !== 4 || !name.trim()}>เข้าห้อง</button>
        <Link href="/party" className="btn btn-ghost">กลับ</Link>
      </div>
    )
  }

  if (!msg) return <div className="party-center"><Wait text={<>กำลังเชื่อมห้อง <b className="mono">{joined}</b> รอจอกลาง...</>} /></div>

  if (msg.lobby.kicked.includes(myId)) {
    return <div className="party-center"><p className="h3">จอกลางนำคุณออกจากห้องแล้ว</p><button className="btn btn-pri" onClick={() => rejoin.current()}>เข้าห้องอีกครั้ง</button><Link href="/party" className="btn btn-sec">กลับ</Link></div>
  }

  const mod = msg.game ? gameById(msg.game.id) : gameById(msg.lobby.gameId)
  const inGame = !!msg.game?.ids.includes(myId)
  const myName = msg.lobby.players.find(p => p.id === myId)?.name ?? name

  return (
    <Ui.Provider value={ui}>
      <div className="bg-phone">
        <header className="bg-phone-h">
          <span className="ic-tile"><Icon name={mod?.logic.icon ?? 'users'} size={18} /></span>
          <div className="grow">
            <b>{msg.game ? mod?.logic.title : 'ห้องรอ'}</b>
            <p className="small muted">{myName} · ห้อง {joined}</p>
          </div>
          <button className="icon-btn" aria-label="เปลี่ยนชื่อหรือห้อง" onClick={() => { setMsg(null); setJoined('') }}><Icon name="settings" size={16} /></button>
        </header>
        <main className="bg-phone-main">
          {msg.game?.look && inGame && mod && me !== undefined && <>
            {/* card-checking pause: the game's own phone view in a 'look' phase shows just the role card */}
            <mod.Phone g={{ ...msg.game.pub, phase: 'look' }} me={me} act={() => {}} />
            <p className="bg-phone-note"><Icon name="lock" size={16} />จำบทของคุณ แล้วรอจอกลางกดเริ่มเกม</p>
          </>}
          {msg.game && !msg.game.look && inGame && mod && me !== undefined && <mod.Phone g={msg.game.pub} me={me} act={a => net.current?.send('act', { id: myId, a })} />}
          {msg.game?.pub?.phase === 'end' && <p className="bg-phone-note"><Icon name="replay" size={16} />รอจอกลางกดเล่นอีกครั้ง หรือเลือกเกมใหม่</p>}
          {msg.game && inGame && me === undefined && <Wait text="กำลังถอดรหัสข้อมูลของคุณ..." />}
          {msg.game && !inGame && <Wait text="มีเกมเล่นอยู่ รอเกมถัดไป" />}
          {!msg.game && (
            <>
              <div className="bg-phone-hero">
                <span className="bg-lookup-ic"><Icon name={mod?.logic.icon ?? 'users'} size={34} /></span>
                <span className="muted">เข้าห้องแล้ว รอจอกลางเริ่มเกม</span>
                <b className="h1">{mod?.logic.title ?? 'บอร์ดเกม'}</b>
              </div>
              {mod && <div className="bg-sec"><b>วิธีเล่น</b><ul className="bg-howto">{mod.howto.map((h, i) => <li key={i}>{h}</li>)}</ul></div>}
              <div className="bg-sec"><b>ผู้เล่นในห้อง {msg.lobby.players.length} คน</b><div className="bg-chips">{msg.lobby.players.map(p => <span key={p.id} className={'bg-chip' + (p.id === myId ? ' ink' : '')}>{p.name}</span>)}</div></div>
            </>
          )}
        </main>
        {err && <div className="bg-toast" onClick={() => setErr('')}>{err}</div>}
      </div>
    </Ui.Provider>
  )
}
