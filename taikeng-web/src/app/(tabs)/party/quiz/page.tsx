import Link from 'next/link'
import { Icon } from '@/components/Icon'

export default function PartyQuizPage() {
  return (
    <div className="party-home">
      <div className="page-head">
        <div>
          <Link href="/party" className="party-back"><Icon name="back" size={16} />เล่นพร้อมกัน</Link>
          <h1 className="h1">ศึกชิงเจ้ายุทธภพแห่งปัญญา</h1>
          <p className="muted">หนึ่งคนเป็น MC ถือคำถามและเฉลยบนมือถือ เพื่อนๆ ดูคำถามบนจอกลางด้วยกัน</p>
        </div>
      </div>
      <div className="party-pick">
        <Link href="/party/quiz/mc" className="card party-pick-card">
          <span className="ic-tile" style={{ background: 'var(--accent)' }}><Icon name="phone" size={24} /></span>
          <b>เป็น MC</b>
          <p className="muted small">เลือกหมวด สร้างห้อง เห็นเฉลย และให้คะแนนทีม</p>
        </Link>
        <Link href="/party/quiz/screen" className="card party-pick-card">
          <span className="ic-tile" style={{ background: 'var(--ink)', color: 'var(--accent)' }}><Icon name="tv" size={24} /></span>
          <b>เปิดจอกลาง</b>
          <p className="muted small">เปิดบนทีวี โน้ตบุ๊ก หรือแท็บเล็ต แล้วใส่รหัสห้องจาก MC</p>
        </Link>
      </div>
      <ol className="party-steps muted">
        <li>MC กด เป็น MC เลือกหมวดคำถามและทีม แล้วกดสร้างห้อง</li>
        <li>เปิดจอกลางบนอีกเครื่อง ใส่รหัสห้อง 4 ตัว</li>
        <li>ผู้เล่นเลือกหมวดและคะแนน 100 200 300 บนกระดาน MC เปิดคำถาม แล้วแตะทีมที่ตอบถูก</li>
      </ol>
    </div>
  )
}
