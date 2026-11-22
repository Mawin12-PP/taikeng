'use client'
import { useState } from 'react'
import { Icon } from '@/components/Icon'
import { Drips, Sparkle } from '@/components/Deco'
import { useSettings, useWallet } from '@/lib/store'

function Switch({ on, set, label }: { on: boolean; set: (v: boolean) => void; label: string }) {
  return <button type="button" role="switch" aria-checked={on} aria-label={label} className="switch" onClick={() => set(!on)}><i /></button>
}

export default function MePage() {
  const [w] = useWallet()
  const [s, setS] = useSettings()
  const [confirm, setConfirm] = useState(false)
  const reset = () => {
    try { Object.keys(localStorage).filter(k => k.startsWith('ll.')).forEach(k => localStorage.removeItem(k)) } catch {}
    window.location.reload()
  }
  return (
    <div className="stack" style={{ maxWidth: 640, margin: '0 auto', gap: 16 }}>
      <div><h1 className="h2">ฉัน</h1><p className="muted">กระเป๋า Token เก็บบนเซิร์ฟเวอร์และแก้จากเบราว์เซอร์ไม่ได้ ส่วนการตั้งค่าเก็บในเครื่องนี้</p></div>
      <div className="card side-card">
        <Drips color="#F5B700" shade="#C79500" />
        <Sparkle size={24} style={{ right: 28, top: 18 }} />
        <span className="eyebrow">กระเป๋าของฉัน</span>
        <span className="big-num"><Icon name="coins" size={22} />{w.balance}</span>
        <p className="muted small">ได้รับทั้งหมด {w.total} Token · 10 คะแนน = 1 Token</p>
      </div>
      <section className="card" style={{ padding: '4px 20px' }}>
        <div className="set-row"><div><b>เสียงเอฟเฟกต์</b><p className="muted small">เสียงตอบถูกและผิด</p></div><Switch on={s.sound} set={v => setS({ ...s, sound: v })} label="เสียงเอฟเฟกต์" /></div>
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
    </div>
  )
}
