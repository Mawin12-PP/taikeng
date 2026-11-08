'use client'
import Link from 'next/link'
import { Icon } from '@/components/Icon'
import { DAILY_GAME } from '@/lib/games'
import { useDaily } from '@/lib/store'
import { todayKey } from '@/lib/util'

export default function DailyPage() {
  const [daily] = useDaily()
  const done = daily?.day === todayKey()
  const d = new Date()
  const label = d.toLocaleDateString('th-TH', { weekday: 'long', day: 'numeric', month: 'long' })
  return (
    <div className="stack" style={{ maxWidth: 640 }}>
      <div>
        <span className="eyebrow">{label}</span>
        <h1 className="h2" style={{ marginTop: 6 }}>ชาเลนจ์ประจำวัน</h1>
        <p className="muted">โจทย์ชุดเดียวกันสำหรับทุกคนในวันนี้ เล่นครั้งแรกของวันรับโบนัส 5 Token</p>
      </div>
      <div className="card" style={{ display: 'grid', gap: 14 }}>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <span className="ic-tile" style={{ background: '#E0F3F1', color: '#0F9D8F' }}><Icon name="flag" size={22} /></span>
          <div><b style={{ fontFamily: 'var(--f-display)', fontWeight: 500 }}>ธงชาติเอเชีย 10 ข้อ</b><p className="muted small">Flag Master · Solo · ข้อละ 25 วินาที</p></div>
        </div>
        {done ? (
          <p className="note"><Icon name="check" size={16} />วันนี้คุณทำได้ {daily?.score} คะแนนและรับโบนัสแล้ว พรุ่งนี้มีชุดใหม่</p>
        ) : (
          <p className="note warn"><Icon name="coins" size={16} />ยังไม่ได้รับโบนัสวันนี้</p>
        )}
        <Link className="btn btn-pri btn-lg" href={'/play/' + DAILY_GAME + '?daily=1&n=10&mode=solo&f.continent=Asia'}>
          <Icon name="play" size={18} />{done ? 'เล่นอีกรอบ (ไม่มีโบนัส)' : 'เริ่มชาเลนจ์'}
        </Link>
      </div>
      <p className="muted small">โจทย์ชุดเดียวกันได้จากเมล็ดสุ่มจากวันที่ ไม่ต้องใช้เซิร์ฟเวอร์ การเก็บโบนัสวันละครั้งตอนนี้บันทึกในเบราว์เซอร์นี้เท่านั้น</p>
    </div>
  )
}
