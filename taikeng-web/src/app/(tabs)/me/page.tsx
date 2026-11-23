'use client'
import { useEffect, useState } from 'react'
import { Icon } from '@/components/Icon'
import { Drips, Sparkle } from '@/components/Deco'
import { REWARDS, type Reward } from '@/lib/rewards'
import { playTap, sfx, type TapStyle } from '@/lib/audio'
import { useSettings, useStore, useWallet, walletChanged, type ColorTheme } from '@/lib/store'

const TAP_STYLES: { id: TapStyle; label: string }[] = [
  { id: 'click', label: 'คลิกใส' },
  { id: 'bubble', label: 'เด้งนุ่ม' },
  { id: 'wood', label: 'เคาะไม้' },
  { id: 'glass', label: 'แก้วใส' },
  { id: 'off', label: 'ปิด' },
]

// swatches show each palette's own colors, whichever theme is active
const THEMES: { id: ColorTheme; label: string; sub: string; dots: string[] }[] = [
  { id: 'bright', label: 'สดใส', sub: 'สีจัด ตัดกันชัด', dots: ['#3FA34D', '#1F4ED8', '#F25C2A', '#F5B700'] },
  { id: 'soft', label: 'นุ่มตา', sub: 'สีอ่อนลง สบายตา', dots: ['#6E9E73', '#56739A', '#E09A7C', '#E2C27A'] },
]

type Voucher = { code: string; rewardId: string; title: string; emoji: string; cost: number; at: number }

function Switch({ on, set, label }: { on: boolean; set: (v: boolean) => void; label: string }) {
  return <button type="button" role="switch" aria-checked={on} aria-label={label} className="switch" onClick={() => set(!on)}><i /></button>
}

function fmtDate(t: number) {
  return new Date(t).toLocaleString('th-TH', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}

function inviteText(v: Voucher) {
  return `🎟️ แลกคูปองจาก ทายเก่ง แล้ว! (${v.code})\n${v.emoji} รางวัล: ${v.title} (${v.cost} Token)\nออกจากห้องมาเจอกันได้แล้ว ห้ามเบี้ยว!`
}

export default function MePage() {
  const [w] = useWallet()
  const [s, setS] = useSettings()
  const [vouchers, setVouchers] = useStore<Voucher[]>('tk.vouchers', [])
  const [confirm, setConfirm] = useState(false)
  const [shopOpen, setShopOpen] = useState(false)
  const [pending, setPending] = useState<Reward | null>(null)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const [justWon, setJustWon] = useState<Voucher | null>(null)
  const [copied, setCopied] = useState<string | null>(null)

  useEffect(() => {
    if (!shopOpen) return
    const h = (e: KeyboardEvent) => { if (e.key === 'Escape') { setShopOpen(false); setPending(null); setJustWon(null); setErr('') } }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [shopOpen])

  const reset = () => {
    try { Object.keys(localStorage).filter(k => k.startsWith('tk.')).forEach(k => localStorage.removeItem(k)) } catch {}
    window.location.reload()
  }

  const copyInvite = async (v: Voucher) => {
    try {
      await navigator.clipboard.writeText(inviteText(v))
      setCopied(v.code)
      setTimeout(() => setCopied(c => (c === v.code ? null : c)), 1800)
    } catch {}
  }

  const redeem = async (r: Reward) => {
    if (busy) return
    setBusy(true); setErr('')
    try {
      const res = await fetch('/api/wallet/redeem', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rewardId: r.id }),
      })
      const data = await res.json()
      if (!res.ok || !data?.ok) {
        setErr(data?.error ?? 'แลกรางวัลไม่สำเร็จ ลองใหม่อีกครั้ง')
        if (s.sound) sfx('bad')
      } else {
        const v: Voucher = data.voucher
        setVouchers([v, ...vouchers].slice(0, 30))
        walletChanged()
        if (s.sound) sfx('ok')
        setPending(null)
        setJustWon(v)
      }
    } catch {
      setErr('เชื่อมต่อไม่ได้ ลองใหม่อีกครั้ง')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="stack" style={{ maxWidth: 640, margin: '0 auto', gap: 16 }}>
      <div><h1 className="h2">ฉัน</h1><p className="muted">กระเป๋า Token เก็บบนเซิร์ฟเวอร์และแก้จากเบราว์เซอร์ไม่ได้ ส่วนการตั้งค่าเก็บในเครื่องนี้</p></div>

      <div className="card side-card">
        <Drips color="var(--mustard)" shade="var(--mustard-edge)" />
        <Sparkle size={24} style={{ right: 28, top: 18 }} />
        <span className="eyebrow">กระเป๋าของฉัน</span>
        <span className="big-num"><Icon name="coins" size={22} />{w.balance}</span>
        <p className="muted small">ได้รับทั้งหมด {w.total} Token · 10 คะแนน = 1 Token</p>
        <div style={{ marginTop: 14 }}>
          <button type="button" className="btn btn-pri rw-open-btn" onClick={() => { setErr(''); setPending(null); setJustWon(null); setShopOpen(true) }}>
            <Icon name="trophy" size={18} />แลกรางวัล
          </button>
        </div>
      </div>

      {vouchers.length > 0 && (
        <section className="card" style={{ display: 'grid', gap: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
            <b>คูปองที่แลกไว้ ({vouchers.length})</b>
            <span className="muted small">แคปหรือคัดลอกส่งชวนเพื่อนได้เลย</span>
          </div>
          <div className="rw-vouchers">
            {vouchers.map(v => (
              <div key={v.code + v.at} className="rw-voucher">
                <span className="rw-v-emoji" aria-hidden>{v.emoji}</span>
                <div className="rw-v-body">
                  <b>{v.title}</b>
                  <small className="muted">{v.code} · {v.cost} Token · {fmtDate(v.at)}</small>
                </div>
                <button type="button" className="btn btn-sec rw-copy" onClick={() => copyInvite(v)}>
                  {copied === v.code ? 'คัดลอกแล้ว!' : 'คัดลอกชวน'}
                </button>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="card" style={{ padding: '4px 20px' }}>
        <div className="set-row theme-row">
          <div><b>ธีมสี</b><p className="muted small">ถ้าสีสดไปจนแสบตา ลองแบบนุ่มตา</p></div>
          <div className="theme-opts" role="radiogroup" aria-label="ธีมสี">
            {THEMES.map(t => {
              const on = (s.theme ?? 'bright') === t.id
              return (
                <button key={t.id} type="button" role="radio" aria-checked={on} className={'theme-opt' + (on ? ' on' : '')} onClick={() => setS({ ...s, theme: t.id })}>
                  <span className="theme-dots" aria-hidden>{t.dots.map(d => <i key={d} style={{ background: d }} />)}</span>
                  <span><b>{t.label}</b><small>{t.sub}</small></span>
                </button>
              )
            })}
          </div>
        </div>
        <div className="set-row"><div><b>เสียงเอฟเฟกต์</b><p className="muted small">เสียงตอบถูกและผิด</p></div><Switch on={s.sound} set={v => setS({ ...s, sound: v })} label="เสียงเอฟเฟกต์" /></div>
        <div className="set-row tap-row">
          <div><b>เสียงกดปุ่ม</b><p className="muted small">แตะเพื่อลองฟังและเลือกโทนที่ชอบ</p></div>
          <div className="chips" role="radiogroup" aria-label="เสียงกดปุ่ม">
            {TAP_STYLES.map(t => (
              <button
                key={t.id}
                type="button"
                className="chip"
                data-no-tap
                aria-pressed={(s.tapStyle ?? 'click') === t.id}
                onClick={() => { setS({ ...s, tapStyle: t.id }); if (s.sound) playTap(t.id) }}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>
        <div className="set-row"><div><b>การสั่น</b><p className="muted small">สั่นเบาๆ เมื่อตอบผิด (ถ้าเครื่องรองรับ)</p></div><Switch on={s.haptics} set={v => setS({ ...s, haptics: v })} label="การสั่น" /></div>
      </section>

      <section className="card" style={{ display: 'grid', gap: 10 }}>
        <b>ล้างข้อมูลในเครื่องนี้</b>
        <p className="muted small">ลบคะแนนสูงสุด ประวัติเกมล่าสุด และการตั้งค่าในเครื่องนี้ (Token ไม่หาย) ย้อนกลับไม่ได้</p>
        {confirm ? (
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn btn-sec" onClick={() => setConfirm(false)}>ยกเลิก</button>
            <button className="btn btn-pri" onClick={reset}>ลบทั้งหมด</button>
          </div>
        ) : <button className="btn btn-sec" style={{ width: 'max-content' }} onClick={() => setConfirm(true)}>ล้างข้อมูล</button>}
      </section>

      {shopOpen && (
        <div className="overlay" role="dialog" aria-modal="true" aria-label="แลกรางวัล" onClick={e => e.target === e.currentTarget && setShopOpen(false)}>
          <div className="sheet rw-sheet">
            <span className="grab" />
            <div className="sheet-h">
              <div className="grow">
                <h2 className="h3">แลกรางวัลชวนเพื่อนออกห้อง</h2>
                <p className="muted small">ยอดคงเหลือของคุณ: <b>{w.balance} Token</b></p>
              </div>
              <button type="button" className="icon-btn" onClick={() => setShopOpen(false)} aria-label="ปิด"><Icon name="x" /></button>
            </div>

            {err && <p className="note warn">{err}</p>}

            {justWon ? (
              <div className="rw-won">
                <span className="rw-won-emoji" aria-hidden>{justWon.emoji}</span>
                <h3>แลกสำเร็จ! {justWon.title}</h3>
                <p className="muted small">รหัสคูปอง <b>{justWon.code}</b> · ใช้ไป {justWon.cost} Token</p>
                <div className="rw-won-actions">
                  <button type="button" className="btn btn-pri" onClick={() => copyInvite(justWon)}>
                    {copied === justWon.code ? 'คัดลอกข้อความแล้ว!' : 'คัดลอกข้อความชวนเพื่อน'}
                  </button>
                  <button type="button" className="btn btn-sec" onClick={() => setJustWon(null)}>ดูรางวัลอื่น</button>
                </div>
              </div>
            ) : (
              <div className="rw-list">
                {REWARDS.map(r => {
                  const canAfford = w.balance >= r.cost
                  const isPending = pending?.id === r.id
                  return (
                    <div key={r.id} className={'rw-item' + (!canAfford ? ' locked' : '')}>
                      <span className="rw-icon" style={{ background: r.color, boxShadow: '0 4px 0 ' + r.shade }} aria-hidden>{r.emoji}</span>
                      <div className="rw-info">
                        <b>{r.title}</b>
                        <p className="muted small">{r.desc}</p>
                        <span className="rw-cost"><Icon name="coins" size={14} />{r.cost} Token</span>
                      </div>
                      <div className="rw-act">
                        {isPending ? (
                          <div className="rw-confirm">
                            <button type="button" className="btn btn-sec" disabled={busy} onClick={() => setPending(null)}>ยกเลิก</button>
                            <button type="button" className="btn btn-pri" disabled={busy} onClick={() => redeem(r)}>{busy ? 'กำลังแลก...' : 'ยืนยัน'}</button>
                          </div>
                        ) : (
                          <button type="button" className="btn btn-pri" disabled={!canAfford} onClick={() => { setErr(''); setPending(r) }}>
                            {canAfford ? 'แลก' : 'ขาด ' + (r.cost - w.balance)}
                          </button>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
