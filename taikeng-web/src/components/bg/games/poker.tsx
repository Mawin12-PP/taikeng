'use client'
// โป๊กเกอร์ (ไพ่จริง + ชิปดิจิทัล): จอกลางคุม Pot/ตำแหน่ง/เทิร์น มือถือกด Bet/Call/Raise
import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { pokerLogic, STREET_LABEL, type PokerPhase, type Pot, type Seat, type Transfer } from '@/lib/bg/poker'
import { Icon } from '../../Icon'
import { QrCode } from '../../party/QrCode'
import { Countdown, Log, useName, useUi, type PhoneProps, type ScreenProps } from '../ui'
import type { GameMod } from '../registry'

const fmt = (n: number) => Number(n || 0).toLocaleString('en-US')

const HAND_RANKS = [
  { rank: '1', name: 'Royal Flush', ex: 'A♠ K♠ Q♠ J♠ 10♠', desc: 'เรียง 10-A ดอกเดียวกัน' },
  { rank: '2', name: 'Straight Flush', ex: '9♥ 8♥ 7♥ 6♥ 5♥', desc: 'เรียง 5 ใบ ดอกเดียวกัน' },
  { rank: '3', name: 'Four of a Kind', ex: 'K♠ K♥ K♦ K♣ 4♠', desc: 'โฟร์การ์ด (เหมือนกัน 4 ใบ)' },
  { rank: '4', name: 'Full House', ex: 'Q♠ Q♥ Q♦ 7♣ 7♠', desc: 'ตอง + คู่' },
  { rank: '5', name: 'Flush', ex: 'A♦ J♦ 9♦ 6♦ 2♦', desc: 'สีเดียวกันทั้ง 5 ใบ' },
  { rank: '6', name: 'Straight', ex: '10♣ 9♦ 8♠ 7♥ 6♣', desc: 'เรียงต่อกัน 5 ใบ (ต่างดอก)' },
  { rank: '7', name: 'Three of a Kind', ex: '8♠ 8♥ 8♦ A♣ 3♠', desc: 'ตอง (เหมือนกัน 3 ใบ)' },
  { rank: '8', name: 'Two Pair', ex: 'J♠ J♦ 5♣ 5♥ A♠', desc: 'สองคู่' },
  { rank: '9', name: 'One Pair', ex: 'A♣ A♥ K♠ 9♦ 4♣', desc: 'หนึ่งคู่' },
  { rank: '10', name: 'High Card', ex: 'A♠ Q♦ 9♣ 6♥ 2♠', desc: 'ไพ่สูง (ไม่มีชุด)' },
]

function seatPosStyle(i: number, n: number): CSSProperties {
  const angle = -Math.PI / 2 + (i / Math.max(1, n)) * Math.PI * 2
  const rx = n <= 4 ? 38 : 42
  const ry = n <= 4 ? 36 : 39
  return {
    left: `${50 + rx * Math.cos(angle)}%`,
    top: `${50 + ry * Math.sin(angle)}%`,
  }
}

function statusText(s: Seat) {
  if (s.status === 'folded') return 'หมอบแล้ว'
  if (s.status === 'allin') return 'All-in'
  if (s.status === 'sitout') return s.waitNextHand ? 'พัก (เข้าตาหน้า)' : 'พักอยู่'
  if (s.status === 'busted') return 'หมดตัว'
  return ''
}

/* ==================== SHARED SCREEN (HOST) ==================== */
function Screen({ g, host }: ScreenProps) {
  const name = useName()
  const { online, room } = useUi()
  const [modal, setModal] = useState<'table' | 'settle' | null>(null)
  const [swapPick, setSwapPick] = useState<string | null>(null)
  const [swapMode, setSwapMode] = useState(false)
  const [rebuyAmt, setRebuyAmt] = useState<number>(g.defaultStack || 1000)
  const [admitStack, setAdmitStack] = useState<number>(g.defaultStack || 1000)
  const [admitPos, setAdmitPos] = useState<number>(g.seats.length)
  const [sbIn, setSbIn] = useState<number>(g.nextSb)
  const [bbIn, setBbIn] = useState<number>(g.nextBb)
  const [anteIn, setAnteIn] = useState<number>(g.nextAnte)

  useEffect(() => {
    setSbIn(g.nextSb)
    setBbIn(g.nextBb)
    setAnteIn(g.nextAnte)
  }, [g.nextSb, g.nextBb, g.nextAnte])

  useEffect(() => {
    if (admitPos > g.seats.length) setAdmitPos(g.seats.length)
  }, [g.seats.length, admitPos])

  const seats: Seat[] = g.seats
  const phase: PokerPhase = g.phase
  const joinUrl = (typeof location !== 'undefined' ? location.origin : '') + '/party/join?room=' + (room ?? '')
  const bustedSeats = seats.filter(s => s.status === 'busted')
  const allInRunout = phase === 'showdown' && seats.filter(s => s.status === 'active').length <= 1
  // cards are physical: the board only shows how many community cards should be open
  const openCards = ({ flop: 3, turn: 4, river: 5, showdown: 5 } as Partial<Record<PokerPhase, number>>)[phase] ?? 0

  const onSeatTap = (id: string) => {
    if (!swapMode) return
    if (!swapPick) { setSwapPick(id); return }
    if (swapPick === id) { setSwapPick(null); return }
    host({ t: 'swapSeats', id1: swapPick, id2: id })
    setSwapPick(null)
  }

  return (
    <div className="bg-stage pk-stage">
      {/* Top header strip */}
      <div className="pk-bar">
        <div className="pk-bar-info">
          <span className="pk-badge ink">ตาที่ {g.handNo}</span>
          <span className="pk-badge">{STREET_LABEL[phase]}</span>
          <span className="pk-badge gold">
            Blind {fmt(g.sb)}/{fmt(g.bb)}{g.ante > 0 ? ` + Ante ${fmt(g.ante)}` : ''}
          </span>
          {g.blindMin > 0 && g.blindNextAt > 0 && phase !== 'end' && (
            <span className="pk-badge">
              Lv.{g.blindLevel} · ถัดไป <Countdown until={g.blindNextAt} />
            </span>
          )}
        </div>
        <div className="bg-row wrap">
          <button
            type="button"
            className={'btn ' + (swapMode ? 'btn-pri' : 'btn-sec')}
            onClick={() => { setSwapMode(v => !v); setSwapPick(null) }}
            title="แตะผู้เล่น 2 คนบนโต๊ะเพื่อสลับตำแหน่ง"
          >
            <Icon name="swap" size={16} />{swapMode ? (swapPick ? `เลือกอีกคนสลับกับ ${name(swapPick)}` : 'แตะ 2 คนเพื่อสลับ') : 'สลับที่บนโต๊ะ'}
          </button>
          <button type="button" className="btn btn-sec" disabled={!g.canUndo} onClick={() => host({ t: 'undo' })}>
            <Icon name="undo" size={16} />ย้อน 1 จังหวะ
          </button>
          <button type="button" className="btn btn-sec pk-mgr-btn" onClick={() => setModal('table')}>
            <Icon name="users" size={16} />จัดการโต๊ะ
            {g.waiting.length > 0 && <span className="pk-dot-badge">{g.waiting.length}</span>}
          </button>
          <button type="button" className="btn btn-sec" onClick={() => setModal('settle')}>
            <Icon name="calculator" size={16} />สรุปบัญชี
          </button>
        </div>
      </div>

      {/* Late-join alert */}
      {g.waiting.length > 0 && (
        <div className="pk-wait-bar">
          <Icon name="users" size={18} />
          <div className="grow">
            <b>มีผู้เล่นใหม่เข้าห้อง:</b>{' '}
            {g.waiting.map((p: { id: string; name: string }) => p.name).join(', ')}
          </div>
          <div className="bg-row wrap">
            {g.waiting.map((p: { id: string; name: string }) => (
              <button key={p.id} type="button" className="btn btn-pri" onClick={() => host({ t: 'admit', id: p.id, stack: g.defaultStack })}>
                <Icon name="plus" size={16} />รับ {p.name} ({fmt(g.defaultStack)})
              </button>
            ))}
            <button type="button" className="btn btn-ghost" onClick={() => setModal('table')}>เลือกตำแหน่ง/ชิป</button>
          </div>
        </div>
      )}

      {/* Oval poker table */}
      {phase !== 'end' && (
        <div className="pk-table-wrap">
          <div className={'pk-table' + (seats.length >= 8 ? ' many' : '')}>
            <div className="pk-center">
              <span className="pk-pot-k">{phase === 'showdown' ? 'Pot รวม' : 'Pot กลาง'}</span>
              <b className="pk-pot-v mono"><i className="pk-chip" aria-hidden />{fmt(g.pot)}</b>
              <div className="pk-board" role="img" aria-label={`ไพ่กองกลางที่ต้องเปิด ${openCards} จาก 5 ใบ`}>
                {[0, 1, 2, 3, 4].map(i => <span key={i} className={'pk-card' + (i < openCards ? ' on' : '')} />)}
              </div>
              {g.pots.length > 1 && (
                <div className="pk-pots-mini">
                  {g.pots.map((p: Pot, idx: number) => (
                    <span key={idx}>{idx === 0 ? 'Main' : `Side ${idx}`}: {fmt(p.amount)}</span>
                  ))}
                </div>
              )}
              {g.currentBet > 0 && phase !== 'showdown' && phase !== 'between' && (
                <span className="pk-cur-bet">ยอดรอบนี้: <b className="mono">{fmt(g.currentBet)}</b></span>
              )}
              {phase === 'between' && (
                <span className="pk-cur-bet">รอเริ่มตาถัดไป</span>
              )}
              {allInRunout && (
                <span className="pk-allin-note">ทุกคน All-in แล้ว! เปิดไพ่กลางให้ครบ 5 ใบ</span>
              )}
            </div>

            {seats.map((s, idx) => {
              const isTurn = g.turnId === s.id
              const isDealer = g.dealerId === s.id
              const isSb = g.sbId === s.id
              const isBb = g.bbId === s.id
              const isOffline = !online.has(s.id) && !s.id.startsWith('l')
              const st = statusText(s)
              const swapped = swapPick === s.id
              return (
                <div
                  key={s.id}
                  style={seatPosStyle(idx, seats.length)}
                  onClick={() => onSeatTap(s.id)}
                  className={
                    'pk-seat' +
                    (isTurn ? ' turn' : '') +
                    (s.status === 'folded' || s.status === 'sitout' || s.status === 'busted' ? ' dim' : '') +
                    (s.status === 'allin' ? ' allin' : '') +
                    (swapMode ? ' swappable' : '') +
                    (swapped ? ' picked' : '')
                  }
                >
                  <div className="pk-seat-top">
                    <span className="pk-seat-no mono">#{idx + 1}</span>
                    <b className={'pk-seat-name' + (isOffline ? ' off' : '')}>{name(s.id)}</b>
                    <span className="pk-roles">
                      {isDealer && <span className="pk-role d" title="Dealer">D</span>}
                      {isSb && <span className="pk-role sb">SB</span>}
                      {isBb && <span className="pk-role bb">BB</span>}
                    </span>
                  </div>
                  <div className="pk-seat-stack mono">{fmt(s.stack)}</div>
                  <div className="pk-seat-meta">
                    {s.bet > 0 && <span className="pk-bet-chip mono"><i className="pk-chip blue" aria-hidden /> {fmt(s.bet)}</span>}
                    {(s.lastAction || st) && (
                      <span className={'pk-act-tag ' + s.status}>{s.lastAction ?? st}</span>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Bottom contextual controls */}
      {phase === 'showdown' && (
        <div className="pk-panel">
          <div className="pk-panel-h">
            <b>{allInRunout ? 'ทุกคน All-in แล้ว — เปิดไพ่กองกลางที่เหลือให้ครบ 5 ใบ แล้วเลือกผู้ชนะแต่ละ Pot' : 'เปิดไพ่จริงแล้วเลือกผู้ชนะ (เลือกหลายคนได้ถ้าเสมอ Split Pot)'}</b>
          </div>
          <div className="pk-showdown-pots">
            {g.pots.map((pot: Pot, pi: number) => (
              <div key={pi} className="pk-sd-pot">
                <div className="bg-sec-h">
                  <b>{pi === 0 ? 'Main Pot' : `Side Pot ${pi}`}</b>
                  <span className="mono pk-sd-amt">{fmt(pot.amount)} ชิป</span>
                </div>
                <div className="bg-pick">
                  {pot.eligible.map(pid => {
                    const picked = (pot.winners ?? []).includes(pid)
                    return (
                      <button
                        key={pid}
                        type="button"
                        className="chip"
                        aria-pressed={picked}
                        onClick={() => host({ t: 'pickWinner', pot: pi, id: pid })}
                      >
                        {picked && <Icon name="check" size={14} />}
                        {name(pid)}
                      </button>
                    )
                  })}
                </div>
              </div>
            ))}
          </div>
          <button
            type="button"
            className="btn btn-pri btn-lg"
            disabled={g.pots.some((p: Pot) => !p.winners?.length)}
            onClick={() => host({ t: 'confirmShowdown' })}
          >
            <Icon name="check" size={18} />ยืนยันจ่าย Pot
          </button>
        </div>
      )}

      {phase === 'between' && (
        <div className="pk-panel">
          {g.lastResult && (
            <div className="pk-result">
              <Icon name="trophy" size={20} />
              <span>
                <b>ผลตาที่ {g.lastResult.handNo}:</b>{' '}
                {g.lastResult.awards.map((a: { id: string; amount: number }) => `${name(a.id)} +${fmt(a.amount)}`).join(' · ')}
              </span>
            </div>
          )}
          {bustedSeats.length > 0 && (
            <div className="pk-rebuy-strip">
              <span className="small">ผู้เล่นชิปหมด:</span>
              {bustedSeats.map(s => (
                <button key={s.id} type="button" className="btn btn-sec" onClick={() => host({ t: 'rebuy', id: s.id, amount: g.defaultStack })}>
                  <Icon name="plus" size={14} />เติม {name(s.id)} +{fmt(g.defaultStack)}
                </button>
              ))}
            </div>
          )}
          <div className="bg-row wrap center">
            <button
              type="button"
              className="btn btn-pri btn-xl"
              disabled={seats.filter(s => s.status !== 'sitout' && s.stack > 0).length < 2}
              onClick={() => host({ t: 'startHand' })}
            >
              <Icon name="play" size={24} />เริ่มตาที่ {g.handNo + 1}
            </button>
          </div>
          {seats.filter(s => s.status !== 'sitout' && s.stack > 0).length < 2 && (
            <p className="note warn center">{'ต้องมีผู้เล่นที่พร้อมและมีชิปอย่างน้อย 2 คน (กด "จัดการโต๊ะ" เพื่อเติมชิปหรือรับคนเข้า)'}</p>
          )}
        </div>
      )}

      {phase === 'end' && (
        <div className="pk-panel">
          <b className="h2">สรุปบัญชีปิดวง · ยุทธจักรเซียนพนัน</b>
          <SettlementTable rows={g.settlement} transfers={g.transfers} />
        </div>
      )}

      <Log lines={g.log} />

      {/* Table Manager Modal */}
      {modal === 'table' && (
        <div className="pk-modal-bg" onClick={() => setModal(null)}>
          <div className="pk-modal" onClick={e => e.stopPropagation()}>
            <div className="bg-sec-h">
              <b className="h3">จัดการโต๊ะ & ลำดับที่นั่ง (ตามเข็มนาฬิกา)</b>
              <button type="button" className="icon-btn" aria-label="ปิด" onClick={() => setModal(null)}><Icon name="x" size={18} /></button>
            </div>

            <div className="pk-modal-body">
              <section className="bg-sec">
                <div className="bg-sec-h">
                  <b>ผู้เล่นบนโต๊ะ ({seats.length} คน)</b>
                  <span className="bg-row">
                    <span className="small muted">จำนวนเติมชิป:</span>
                    <input className="input bg-num" type="number" min={10} step={50} value={rebuyAmt} onChange={e => setRebuyAmt(Math.max(10, Number(e.target.value) || 0))} />
                  </span>
                </div>
                <ol className="pk-mgr-list">
                  {seats.map((s, i) => (
                    <li key={s.id}>
                      <span className="pk-mgr-no mono">#{i + 1}</span>
                      <div className="grow">
                        <b>{name(s.id)}</b>
                        <span className="small muted"> · ชิป <span className="mono">{fmt(s.stack)}</span></span>
                        {g.dealerId === s.id && <span className="pk-role d">D</span>}
                        {s.status === 'sitout' && <span className="pk-tag">{s.waitNextHand ? 'เข้าตาหน้า' : 'พัก'}</span>}
                        {s.status === 'busted' && <span className="pk-tag bad">หมดตัว</span>}
                        {s.sitoutNextHand && <span className="pk-tag">พักตาหน้า</span>}
                      </div>
                      <div className="bg-row wrap">
                        <button type="button" className="icon-btn sm" disabled={i === 0} title="เลื่อนขึ้น" onClick={() => host({ t: 'moveSeat', id: s.id, dir: -1 })}><Icon name="up" size={14} /></button>
                        <button type="button" className="icon-btn sm" disabled={i === seats.length - 1} title="เลื่อนลง" onClick={() => host({ t: 'moveSeat', id: s.id, dir: 1 })}><Icon name="down" size={14} /></button>
                        <button type="button" className="btn btn-ghost sm" disabled={g.dealerId === s.id} onClick={() => host({ t: 'setDealer', id: s.id })}>ตั้งเป็น D</button>
                        <button type="button" className="btn btn-sec sm" onClick={() => host({ t: 'rebuy', id: s.id, amount: rebuyAmt })}>+{fmt(rebuyAmt)}</button>
                        <button type="button" className="btn btn-sec sm" onClick={() => host({ t: 'toggleSitout', id: s.id })}>
                          {s.status === 'sitout' ? (phase === 'between' ? 'กลับมาเล่น' : s.waitNextHand ? 'ยังพัก' : 'เล่นตาหน้า') : 'พัก'}
                        </button>
                        <button type="button" className="btn btn-ghost sm" onClick={() => host({ t: 'cashOut', id: s.id })}>ออกจากโต๊ะ</button>
                      </div>
                    </li>
                  ))}
                </ol>
              </section>

              {(g.waiting.length > 0 || g.rejoinable.length > 0) && (
                <section className="bg-sec">
                  <b>ผู้เล่นรอเข้าโต๊ะ / กลับเข้าโต๊ะ</b>
                  <div className="bg-row wrap">
                    <label className="bg-row">
                      <span className="small">ชิปเริ่มต้น:</span>
                      <input className="input bg-num" type="number" min={10} step={50} value={admitStack} onChange={e => setAdmitStack(Math.max(10, Number(e.target.value) || 0))} />
                    </label>
                    <label className="bg-row">
                      <span className="small">แทรกที่นั่ง:</span>
                      <select className="input bg-num" value={admitPos} onChange={e => setAdmitPos(Number(e.target.value))}>
                        {seats.map((s, i) => <option key={s.id} value={i}>ก่อน #{i + 1} ({name(s.id)})</option>)}
                        <option value={seats.length}>ต่อท้าย (#{seats.length + 1})</option>
                      </select>
                    </label>
                  </div>
                  <div className="bg-row wrap">
                    {[...g.waiting, ...g.rejoinable].map((p: { id: string; name: string }) => (
                      <button key={p.id} type="button" className="btn btn-pri" onClick={() => host({ t: 'admit', id: p.id, stack: admitStack, idx: admitPos })}>
                        <Icon name="plus" size={16} />รับ {p.name} เข้าที่นั่ง #{admitPos + 1}
                      </button>
                    ))}
                  </div>
                </section>
              )}

              <div className="pk-modal-2col">
                <section className="bg-sec">
                  <b>ปรับ Blind {phase === 'between' ? '(มีผลทันที)' : '(มีผลตาถัดไป)'}</b>
                  <div className="bg-row wrap">
                    <label className="bg-row"><span className="small">SB</span><input className="input bg-num" type="number" min={1} value={sbIn} onChange={e => setSbIn(Number(e.target.value) || 1)} /></label>
                    <label className="bg-row"><span className="small">BB</span><input className="input bg-num" type="number" min={1} value={bbIn} onChange={e => setBbIn(Number(e.target.value) || 1)} /></label>
                    <label className="bg-row"><span className="small">Ante</span><input className="input bg-num" type="number" min={0} value={anteIn} onChange={e => setAnteIn(Number(e.target.value) || 0)} /></label>
                    <button type="button" className="btn btn-sec" onClick={() => host({ t: 'setBlinds', sb: sbIn, bb: bbIn, ante: anteIn })}>บันทึก Blind</button>
                  </div>
                </section>

                {room && (
                  <section className="bg-sec pk-qr-box">
                    <b>ชวนเพื่อนเข้าเพิ่ม (ห้อง {room})</b>
                    <div className="bg-row">
                      <QrCode text={joinUrl} size={110} label={'QR เข้าห้อง ' + room} />
                      <div className="small muted">ให้เพื่อนสแกน QR หรือเข้าที่รหัส <b className="mono">{room}</b> แล้วกดรับเข้าโต๊ะได้เลย</div>
                    </div>
                  </section>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Settlement Modal */}
      {modal === 'settle' && (
        <div className="pk-modal-bg" onClick={() => setModal(null)}>
          <div className="pk-modal" onClick={e => e.stopPropagation()}>
            <div className="bg-sec-h">
              <b className="h3">สรุปบัญชีผู้เล่น & ยอดโอนสุทธิ</b>
              <button type="button" className="icon-btn" aria-label="ปิด" onClick={() => setModal(null)}><Icon name="x" size={18} /></button>
            </div>
            <SettlementTable rows={g.settlement} transfers={g.transfers} />
            <div className="bg-row wrap">
              {phase === 'between' ? (
                <button type="button" className="btn btn-pri" onClick={() => { host({ t: 'endGame' }); setModal(null) }}>
                  <Icon name="check" size={16} />จบวงและสรุปยอดถาวร
                </button>
              ) : (
                <span className="small muted">หากต้องการปิดวง กรุณาเล่นตานี้ให้จบก่อน</span>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function SettlementTable({
  rows,
  transfers,
  myId,
}: {
  rows: { id: string; name: string; buyIn: number; stack: number; net: number; active: boolean }[]
  transfers: Transfer[]
  myId?: string
}) {
  return (
    <div className="bg-stack">
      <div className="pk-settle-wrap">
        <table className="pk-settle">
          <thead>
            <tr><th>ผู้เล่น</th><th>Buy-in</th><th>คงเหลือ</th><th>สุทธิ (+/-)</th></tr>
          </thead>
          <tbody>
            {rows.map(r => (
              <tr key={r.id} className={myId && r.id === myId ? 'me' : ''}>
                <td>{r.name}{!r.active && <small className="muted"> (ออกแล้ว)</small>}</td>
                <td className="mono">{fmt(r.buyIn)}</td>
                <td className="mono">{fmt(r.stack)}</td>
                <td className={'mono ' + (r.net > 0 ? 'pos' : r.net < 0 ? 'neg' : '')}>
                  {r.net > 0 ? '+' : ''}{fmt(r.net)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="pk-transfers">
        <div className="bg-sec-h">
          <b>สรุปการโอน (โอนน้อยครั้งที่สุด)</b>
          <span className="pk-tag">{transfers.length ? `${transfers.length} รายการ` : 'ลงตัวพอดี'}</span>
        </div>
        {transfers.length === 0 ? (
          <p className="muted small">ทุกคนเท่าทุนพอดี ไม่ต้องโอนให้กัน</p>
        ) : (
          <ul className="pk-tx-list">
            {transfers.map((t, i) => {
              const mine = myId && (t.fromId === myId || t.toId === myId)
              return (
                <li key={i} className={mine ? 'mine' : ''}>
                  <span className="pk-tx-from">{t.fromName}</span>
                  <Icon name="arrow-right" size={16} />
                  <span className="pk-tx-to">{t.toName}</span>
                  <b className="pk-tx-amt mono">{fmt(t.amount)}</b>
                </li>
              )
            })}
          </ul>
        )}
      </div>
    </div>
  )
}

/* ==================== PHONE CONTROLLER ==================== */
function Phone({ g, me, act }: PhoneProps) {
  const name = useName()
  const { myId } = useUi()
  const [raiseTo, setRaiseTo] = useState<number>(0)
  const [showRanks, setShowRanks] = useState(false)
  const [confirmFold, setConfirmFold] = useState(false)
  const prevTurn = useRef(false)

  const seated = !!me?.seated
  const seat: Seat | undefined = me?.seat
  const isTurn = !!me?.isTurn && g.phase !== 'between' && g.phase !== 'showdown' && g.phase !== 'end'

  // Reset raise slider & fold guard whenever it becomes our turn
  useEffect(() => {
    if (isTurn && !prevTurn.current) {
      setRaiseTo(me?.minBet ?? 0)
      setConfirmFold(false)
      if (typeof navigator !== 'undefined' && 'vibrate' in navigator) {
        try { navigator.vibrate([60, 40, 60]) } catch {}
      }
    }
    if (!isTurn) setConfirmFold(false)
    prevTurn.current = isTurn
  }, [isTurn, me?.minBet])

  if (g.phase === 'end') {
    const myRow = (g.settlement as { id: string; buyIn: number; stack: number; net: number }[]).find(r => r.id === myId)
    const myTx = (g.transfers as Transfer[]).filter(t => t.fromId === myId || t.toId === myId)
    return (
      <div className="bg-stack pk-phone">
        {myRow && (
          <div className="pk-phone-card">
            <span className="small muted">ยอดสุทธิของคุณ</span>
            <b className={'pk-phone-stack mono ' + (myRow.net > 0 ? 'pos' : myRow.net < 0 ? 'neg' : '')}>
              {myRow.net > 0 ? '+' : ''}{fmt(myRow.net)}
            </b>
            <div className="pk-phone-stats">
              <span>Buy-in <b className="mono">{fmt(myRow.buyIn)}</b></span>
              <span>คงเหลือ <b className="mono">{fmt(myRow.stack)}</b></span>
            </div>
          </div>
        )}
        {myTx.length > 0 && (
          <div className="bg-sec">
            <b>รายการโอนของคุณ</b>
            <ul className="pk-tx-list">
              {myTx.map((t, i) => (
                <li key={i} className="mine">
                  <span className="pk-tx-from">{t.fromId === myId ? 'คุณ' : t.fromName}</span>
                  <Icon name="arrow-right" size={16} />
                  <span className="pk-tx-to">{t.toId === myId ? 'คุณ' : t.toName}</span>
                  <b className="pk-tx-amt mono">{fmt(t.amount)}</b>
                </li>
              ))}
            </ul>
          </div>
        )}
        <div className="bg-sec">
          <SettlementTable rows={g.settlement} transfers={g.transfers} myId={myId} />
        </div>
      </div>
    )
  }

  if (!seated) {
    return (
      <div className="bg-stack pk-phone">
        <div className="bg-lookup">
          <span className="bg-lookup-ic"><Icon name="coins" size={32} /></span>
          <b className="h2">{me?.cashedOut ? 'คุณออกจากโต๊ะแล้ว' : 'รอ Host กดรับเข้าโต๊ะ'}</b>
          <p className="muted">
            {me?.cashedOut
              ? 'หากต้องการกลับเข้าเล่นใหม่ ให้บอก Host กดรับคุณในเมนูจัดการโต๊ะ'
              : 'บอก Host กดรับชื่อของคุณบนจอกลางเพื่อเข้าวงได้เลย'}
          </p>
        </div>
        <HandRanksCard open={showRanks} toggle={() => setShowRanks(v => !v)} />
      </div>
    )
  }

  const minBet = Number(me.minBet || 0)
  const maxBet = Number(me.maxBet || 0)
  const toCall = Number(me.toCall || 0)
  const canRaise = !!me.canRaise
  const target = Math.max(minBet, Math.min(maxBet, raiseTo || minBet))
  const callAmt = Math.min(toCall, seat!.stack)
  const bb = Number(g.bb || 20)

  const clampTarget = (v: number) => Math.max(minBet, Math.min(maxBet, Math.round(v)))
  const potBet = g.currentBet === 0 ? g.pot : g.currentBet + g.pot + toCall
  const halfPot = g.currentBet === 0 ? Math.max(bb, Math.round(g.pot / 2)) : g.currentBet + Math.round((g.pot + toCall) / 2)

  return (
    <div className="bg-stack pk-phone">
      {/* Pocket stack & position */}
      <div className={'pk-phone-card' + (isTurn ? ' turn' : '')}>
        <div className="pk-phone-top">
          <span className="pk-seat-no mono">ที่นั่ง #{me.seatNo}</span>
          <div className="pk-roles">
            {me.isDealer && <span className="pk-role d">Dealer</span>}
            {me.isSb && <span className="pk-role sb">SB</span>}
            {me.isBb && <span className="pk-role bb">BB</span>}
          </div>
        </div>
        <span className="small muted">ชิปในกระเป๋า (Pocket)</span>
        <b className="pk-phone-stack mono"><i className="pk-chip" aria-hidden />{fmt(seat!.stack)}</b>
        <div className="pk-phone-stats">
          <span>วางรอบนี้ <b className="mono">{fmt(seat!.bet)}</b></span>
          <span>Pot กลาง <b className="mono">{fmt(g.pot)}</b></span>
          <span>Blind <b className="mono">{fmt(g.sb)}/{fmt(g.bb)}</b></span>
        </div>
      </div>

      {/* Turn / status banner */}
      {isTurn ? (
        <div className="pk-turn-banner">
          <b>ถึงตาคุณแล้ว!</b>
          <span>{toCall > 0 ? `ต้องตาม ${fmt(callAmt)} ชิป` : 'ยังไม่มีใคร Bet (Check ฟรีได้)'}</span>
        </div>
      ) : (
        <div className="pk-wait-banner">
          {g.phase === 'between' && 'พักระหว่างตา · รอ Host เริ่มตาถัดไป'}
          {g.phase === 'showdown' && 'ช่วงเปิดไพ่จริง · รอ Host เลือกผู้ชนะ'}
          {g.phase === 'end' && 'ปิดวงแล้ว · ดูสรุปบัญชีบนจอกลาง'}
          {(g.phase === 'preflop' || g.phase === 'flop' || g.phase === 'turn' || g.phase === 'river') && (
            seat!.status === 'folded' ? 'หมอบแล้ว · รอตาถัดไป' :
            seat!.status === 'allin' ? 'All-in แล้ว! รอเปิดไพ่ตัดสิน' :
            seat!.status === 'sitout' ? (seat!.waitNextHand ? 'กำลังพัก · จะเข้าเล่นตาหน้า' : 'กำลังพักอยู่') :
            seat!.status === 'busted' ? 'ชิปหมดแล้ว · ขอเติมชิปกับ Host' :
            <>รอตาของ <b>{name(g.turnId)}</b></>
          )}
        </div>
      )}

      {/* Betting controls when it's my turn */}
      {isTurn && (
        <div className="bg-sec pk-controls">
          <div className="pk-main-acts">
            {toCall === 0 ? (
              <button type="button" className="btn btn-pri btn-lg grow" onClick={() => act({ t: 'check' })}>
                <Icon name="check" size={18} />Check (ผ่าน)
              </button>
            ) : (
              <>
                <button
                  type="button"
                  className={'btn btn-lg ' + (confirmFold ? 'pk-fold-confirm' : 'btn-sec')}
                  onClick={() => confirmFold ? act({ t: 'fold' }) : setConfirmFold(true)}
                >
                  {confirmFold ? 'กดซ้ำเพื่อหมอบ' : 'หมอบ (Fold)'}
                </button>
                <button type="button" className="btn btn-pri btn-lg grow" onClick={() => act({ t: 'call' })}>
                  {seat!.stack <= toCall ? `All-in ${fmt(callAmt)}` : `Call ${fmt(callAmt)}`}
                </button>
              </>
            )}
          </div>

          {canRaise && (
            <div className="pk-raise-box">
              <div className="bg-sec-h">
                <b>{g.currentBet === 0 ? 'Bet (เปิดเดิมพัน)' : 'Raise (เกทับเป็นยอดรวม)'}</b>
                <b className="mono pk-raise-val">
                  {target === maxBet ? `All-in ${fmt(maxBet)}` : fmt(target)}
                </b>
              </div>

              <div className="pk-presets">
                <button type="button" className="chip" onClick={() => setRaiseTo(minBet)}>Min ({fmt(minBet)})</button>
                <button type="button" className="chip" onClick={() => setRaiseTo(clampTarget(halfPot))}>½ Pot</button>
                <button type="button" className="chip" onClick={() => setRaiseTo(clampTarget(potBet))}>Pot</button>
                <button type="button" className="chip" onClick={() => setRaiseTo(maxBet)}>All-in</button>
              </div>

              <div className="pk-slider-row">
                <button type="button" className="icon-btn" aria-label="ลด" onClick={() => setRaiseTo(clampTarget(target - bb))}><Icon name="minus" size={16} /></button>
                <input
                  className="pk-slider"
                  type="range"
                  min={minBet}
                  max={maxBet}
                  step={1}
                  value={target}
                  onChange={e => {
                    const v = Number(e.target.value)
                    if (maxBet - minBet <= bb || v >= maxBet - Math.floor(bb / 2)) {
                      setRaiseTo(v >= maxBet - Math.floor(bb / 2) ? maxBet : v)
                    } else {
                      const snapped = minBet + Math.round((v - minBet) / bb) * bb
                      setRaiseTo(clampTarget(snapped))
                    }
                  }}
                />
                <button type="button" className="icon-btn" aria-label="เพิ่ม" onClick={() => setRaiseTo(clampTarget(target + bb))}><Icon name="plus" size={16} /></button>
              </div>

              <button type="button" className="btn btn-pri btn-lg pk-raise-go" onClick={() => act({ t: 'bet', to: target })}>
                {target === maxBet
                  ? `All-in ${fmt(maxBet)}!`
                  : `${g.currentBet === 0 ? 'Bet' : 'Raise เป็น'} ${fmt(target)}`}
              </button>
            </div>
          )}
        </div>
      )}

      <HandRanksCard open={showRanks} toggle={() => setShowRanks(v => !v)} />
    </div>
  )
}

function HandRanksCard({ open, toggle }: { open: boolean; toggle: () => void }) {
  return (
    <div className="bg-sec">
      <button type="button" className="bg-sec-h pk-rank-toggle" onClick={toggle}>
        <b><Icon name="book" size={16} /> คู่มือเรียงไพ่ Poker (ใหญ่ → เล็ก)</b>
        <Icon name={open ? 'up' : 'down'} size={18} />
      </button>
      {open && (
        <ol className="pk-ranks">
          {HAND_RANKS.map(r => (
            <li key={r.rank}>
              <span className="pk-rank-no mono">{r.rank}</span>
              <div className="grow">
                <b>{r.name}</b> <small className="muted">· {r.desc}</small>
                <div className="pk-rank-ex mono">{r.ex}</div>
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  )
}

const mod: GameMod = {
  logic: pokerLogic,
  Screen,
  Phone,
  anyJoin: true,
  howto: [
    'เล่นด้วยไพ่จริงบนโต๊ะ จอกลางคอยคุม Pot ตำแหน่ง และลำดับเทิร์น',
    'เรียงลำดับชื่อผู้เล่นตามเข็มนาฬิกาให้ตรงวงจริง (สลับระหว่างเล่นได้ตลอด)',
    'มือถือแต่ละคนใช้ดูชิปตัวเองและกด Fold / Check / Call / Raise / All-in',
    'ตอน Showdown เปิดไพ่จริง แล้วให้จอกลางกดเลือกผู้ชนะ (รองรับ Side Pot และ Split Pot)',
  ],
}

export default mod
