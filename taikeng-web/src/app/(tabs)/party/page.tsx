import Link from 'next/link'
import { Icon } from '@/components/Icon'

// party games: each one has its own page; more board games come later
const PARTY_GAMES = [
  { href: '/party/quiz', title: 'ตอบคำถามกระดานคะแนน', tagline: '20 หมวด 3 ระดับ 100 200 300 คะแนน · MC ถือเฉลย เพื่อนดูคำถามบนจอกลาง', icon: 'board', players: '2 ทีมขึ้นไป' },
]

export default function PartyPage() {
  return (
    <div className="party-home">
      <div className="page-head">
        <div>
          <h1 className="h1">เล่นพร้อมกัน</h1>
          <p className="muted">เกมสำหรับเล่นเป็นกลุ่ม เลือกเกมที่จะเล่น</p>
        </div>
      </div>
      <div className="party-pick">
        {PARTY_GAMES.map(g => (
          <Link key={g.href} href={g.href} className="game-card">
            <div className="gc-top">
              <span className="ic-tile" style={{ background: 'var(--accent)' }}><Icon name={g.icon} size={24} /></span>
              <span className="tag"><Icon name="users" size={12} /> {g.players}</span>
            </div>
            <div>
              <b>{g.title}</b>
              <p>{g.tagline}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
