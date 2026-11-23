'use client'
import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Icon } from '../Icon'
import { cleanCode, joinRoom, LEVELS, type PubState } from '@/lib/party'

function Scores({ st, big }: { st: PubState; big?: boolean }) {
  const rows = st.teams.map((t, i) => ({ ...t, i }))
  const order = big ? [...rows].sort((a, b) => b.score - a.score) : rows
  return (
    <div className={'party-scores' + (big ? ' big' : '')}>
      {order.map((t, k) => (
        <div key={t.i} className={'party-sc' + (st.winner === t.i ? ' win' : '')}>
          {big && <span className="mono">{k + 1}</span>}
          <span className="grow">{t.name}</span>
          <b className="mono">{t.score}</b>
        </div>
      ))}
    </div>
  )
}

function Board({ st }: { st: PubState }) {
  return (
    <div className="party-board" style={{ ['--cols' as any]: st.board.length }}>
      {st.board.map(c => (
        <div key={c.id} className="party-board-col">
          <div className="party-board-h"><Icon name={c.icon} size={22} /><span>{c.title}</span></div>
          {c.cells.map((x, i) => (
            <div key={i} className={'party-board-cell' + (x.done ? ' done' : '')}>
              {x.done ? (x.winner != null && x.winner >= 0 ? <small>{st.teams[x.winner]?.name}</small> : null) : x.points}
            </div>
          ))}
        </div>
      ))}
    </div>
  )
}

export function PartyScreen({ initialCode }: { initialCode: string }) {
  const [code, setCode] = useState(cleanCode(initialCode))
  const [joined, setJoined] = useState('')
  const [st, setSt] = useState<PubState | null>(null)
  const [mc, setMc] = useState(0)
  const [live, setLive] = useState(true)

  useEffect(() => {
    if (!joined) return
    const r = joinRoom(joined, 'screen')
    setLive(r.live)
    r.on('state', (p: PubState) => { if (p?.v === 2) setSt(p) })
    r.on('_ready', () => r.send('hello', null))
    r.onPeers(setMc)
    return () => r.close()
  }, [joined])

  const join = () => {
    if (code.length !== 4) return
    setSt(null)
    setJoined(code)
  }

  if (!joined) {
    return (
      <div className="party-center">
        <Icon name="tv" size={40} />
        <h1 className="h2">จอกลาง</h1>
        <p className="muted">ใส่รหัสห้อง 4 ตัวจากมือถือของ MC</p>
        <input
          className="input party-code-in"
          value={code}
          onChange={e => setCode(cleanCode(e.target.value))}
          onKeyDown={e => e.key === 'Enter' && join()}
          placeholder="ABCD"
          aria-label="รหัสห้อง"
          autoCapitalize="characters"
          autoComplete="off"
          autoFocus
        />
        <button className="btn btn-pri btn-lg" onClick={join} disabled={code.length !== 4}>เข้าห้อง</button>
        <Link href="/party/quiz" className="btn btn-ghost">กลับ</Link>
      </div>
    )
  }

  if (!st) {
    return (
      <div className="party-center">
        <div className="spinner" />
        <p className="muted">กำลังเชื่อมห้อง <b className="mono">{joined}</b> รอ MC...</p>
        {!live && <p className="note warn"><Icon name="alert" size={16} />โหมดทดสอบ: ยังไม่ได้ตั้งค่า Supabase ใช้ได้เฉพาะแท็บในเบราว์เซอร์เดียวกัน</p>}
        <button className="btn btn-ghost" onClick={() => setJoined('')}>เปลี่ยนรหัสห้อง</button>
      </div>
    )
  }

  const total = st.board.length * LEVELS.length
  const left = st.board.reduce((n, c) => n + c.cells.filter(x => !x.done).length, 0)
  const cat = st.cur ? st.board[st.cur.cat] : undefined
  const lv = st.cur ? LEVELS[st.cur.level] : undefined
  const won = st.winner != null && st.winner >= 0

  return (
    <div className="party-screen">
      <header className="party-bar">
        {cat && lv ? (
          <>
            <span className="ic-tile" style={{ background: 'var(--accent)' }}><Icon name={cat.icon} size={22} /></span>
            <div className="grow">
              <p className="small muted">หมวด</p>
              <b className="party-bar-title">{cat.title}</b>
            </div>
            <div className="party-count">
              <b className="mono">{lv.points}</b>
              <span className="small muted">คะแนน · {lv.label}</span>
            </div>
          </>
        ) : (
          <div className="grow"><b className="party-bar-title">กระดานคำถาม</b></div>
        )}
        <div className="party-count">
          <b className="mono">{left}<span>/{total}</span></b>
          <span className="small muted">ข้อที่เหลือ</span>
        </div>
        <span className={'party-room' + (mc ? '' : ' off')} title={mc ? 'MC ออนไลน์' : 'MC หลุด'}>ห้อง <b className="mono">{joined}</b></span>
      </header>

      <main className="party-main">
        {st.phase === 'lobby' && (
          <div className="party-center">
            <p className="muted">ห้อง</p>
            <p className="party-code">{joined}</p>
            <p className="h3">รอ MC เริ่มเกม</p>
            <p className="muted">{st.board.map(c => c.title).join(' · ')}</p>
          </div>
        )}

        {st.phase === 'board' && <Board st={st} />}

        {(st.phase === 'question' || st.phase === 'reveal') && st.cur && (
          <div className="party-q-wrap">
            <p className="party-question">{st.cur.text}</p>
            {st.phase === 'reveal' && st.answer && (
              <div className={'party-reveal' + (won ? ' ok' : '')}>
                <span className="small">{won ? st.teams[st.winner as number]?.name + ' ตอบถูก +' + lv?.points : 'เฉลย'}</span>
                <b>{st.answer.answer}</b>
                {st.answer.note && <span>{st.answer.note}</span>}
              </div>
            )}
          </div>
        )}

        {st.phase === 'end' && (
          <div className="party-center">
            <Icon name="trophy" size={48} />
            <h1 className="h1">ผลรวม</h1>
            <Scores st={st} big />
          </div>
        )}
      </main>

      {st.phase !== 'end' && <footer className="party-foot"><Scores st={st} /></footer>}
    </div>
  )
}
