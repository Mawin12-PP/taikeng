'use client'
import { useEffect, useRef, useState } from 'react'
import { usePathname } from 'next/navigation'
import { Icon } from './Icon'
import { useQuestionCtx } from '@/lib/feedback-context'

const KINDS = [
  { v: 'bug', label: 'บัค / ใช้งานไม่ได้' },
  { v: 'question', label: 'คำถามหรือเฉลยผิด' },
  { v: 'idea', label: 'ข้อเสนอแนะ' },
  { v: 'other', label: 'อื่นๆ' },
] as const
type Kind = (typeof KINDS)[number]['v']
type Status = 'idle' | 'sending' | 'done' | 'error'

export function FeedbackButton() {
  const path = usePathname()
  const qctx = useQuestionCtx()
  const [open, setOpen] = useState(false)
  const [kind, setKind] = useState<Kind>('bug')
  const [msg, setMsg] = useState('')
  const [withQ, setWithQ] = useState(true)
  const [status, setStatus] = useState<Status>('idle')
  const [err, setErr] = useState('')
  const area = useRef<HTMLTextAreaElement>(null)
  // freeze what the player was looking at when the sheet opened
  const [frozen, setFrozen] = useState(qctx)
  const [frozenPage, setFrozenPage] = useState('')

  const inPlay = path.startsWith('/play')

  useEffect(() => {
    if (!open) return
    const t = setTimeout(() => area.current?.focus(), 50)
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false) }
    window.addEventListener('keydown', onKey)
    return () => { clearTimeout(t); window.removeEventListener('keydown', onKey) }
  }, [open])

  if (path.startsWith('/admin') || (path.startsWith('/party/') && path.endsWith('/screen'))) return null // the shared screen is for watching, not typing
  if (path === '/party/host' || path === '/party/join' || path === '/party/test') return null // board game screens and phones are full screen

  function show() {
    setFrozen(qctx)
    setFrozenPage(location.pathname + location.search)
    setWithQ(true)
    setKind(qctx ? 'question' : 'bug')
    setStatus('idle')
    setErr('')
    setOpen(true)
  }

  async function send() {
    if (msg.trim().length < 3) { setErr('พิมพ์รายละเอียดสั้นๆ อย่างน้อย 3 ตัวอักษร'); return }
    setStatus('sending')
    setErr('')
    try {
      const r = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          kind,
          message: msg,
          page: frozenPage,
          question: withQ ? frozen : null,
          device: { w: window.innerWidth, h: window.innerHeight, ua: navigator.userAgent },
        }),
      })
      if (r.status === 429) { setErr('ส่งถี่เกินไป ลองใหม่ในอีกสักครู่'); setStatus('error'); return }
      if (!r.ok) throw new Error(String(r.status))
      setStatus('done')
      setMsg('')
    } catch {
      setErr('ส่งไม่สำเร็จ ลองใหม่อีกครั้ง')
      setStatus('error')
    }
  }

  return (
    <>
      <button type="button" className={'fb-fab' + (inPlay ? ' in-play' : '')} onClick={show} aria-label="ส่งความเห็นหรือแจ้งปัญหา">
        <Icon name="messages" size={18} /><span>ส่งความเห็น</span>
      </button>
      {open && (
        <div className="overlay fb-overlay" role="dialog" aria-modal="true" aria-label="ส่งความเห็น" onClick={e => { if (e.target === e.currentTarget) setOpen(false) }}>
          <div className="sheet">
            <div className="grab" />
            <div className="sheet-h">
              <div className="grow">
                <h2 className="h3">ส่งความเห็น</h2>
                <p className="muted fb-sub">เกมยังอยู่ในช่วงทดสอบ ทุกข้อความช่วยให้เราแก้ได้ตรงจุด</p>
              </div>
              <button className="icon-btn" onClick={() => setOpen(false)} aria-label="ปิด"><Icon name="x" /></button>
            </div>

            {status === 'done' ? (
              <div className="fb-done">
                <div className="note"><Icon name="check" size={16} />ขอบคุณ ส่งความเห็นเรียบร้อยแล้ว</div>
                <button className="btn btn-pri" onClick={() => setOpen(false)}>ปิด</button>
              </div>
            ) : (
              <>
                <div>
                  <span className="lbl">เรื่องอะไร</span>
                  <div className="chips">
                    {KINDS.map(k => (
                      <button key={k.v} type="button" className="chip" aria-pressed={kind === k.v} onClick={() => setKind(k.v)}>{k.label}</button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="lbl" htmlFor="fb-msg">รายละเอียด</label>
                  <textarea
                    id="fb-msg"
                    ref={area}
                    className="fb-text"
                    rows={5}
                    maxLength={1000}
                    value={msg}
                    onChange={e => setMsg(e.target.value)}
                    placeholder={kind === 'question' ? 'เช่น เฉลยไม่ถูก มีคำตอบอื่นที่ถูกด้วย ภาพไม่ตรงกับคำถาม' : 'อธิบายสิ่งที่เจอ หรืออยากให้ปรับอะไร'}
                  />
                  <p className="muted fb-count">{msg.length} / 1000</p>
                </div>

                <div className="fb-ctx">
                  <b>ระบบจะแนบข้อมูลนี้ไปให้อัตโนมัติ</b>
                  <p>หน้า: <code>{frozenPage || path}</code></p>
                  {frozen ? (
                    <label className="fb-check">
                      <input type="checkbox" checked={withQ} onChange={e => setWithQ(e.target.checked)} />
                      <span>
                        เกม {frozen.gameTitle} ข้อ {frozen.index} / {frozen.total}
                        <small>{frozen.text || frozen.prompt}</small>
                        <small>เฉลย: {frozen.answer} · รหัสข้อ: {frozen.qid}</small>
                      </span>
                    </label>
                  ) : (
                    <p className="muted">ไม่ได้อยู่ในเกม จึงไม่มีข้อคำถามแนบ</p>
                  )}
                </div>

                {err && <p className="fb-err" role="alert"><Icon name="alert" size={14} />{err}</p>}
                <button className="btn btn-pri btn-lg" onClick={send} disabled={status === 'sending'}>
                  {status === 'sending' ? 'กำลังส่ง…' : 'ส่งความเห็น'}
                </button>
              </>
            )}
          </div>
        </div>
      )}
    </>
  )
}
