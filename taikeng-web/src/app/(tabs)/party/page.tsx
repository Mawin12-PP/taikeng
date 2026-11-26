import Link from 'next/link'
import { Icon } from '@/components/Icon'
import { BG_CATALOG } from '@/lib/bg/catalog'

// party games: the quiz board has its own page; board games open a room on /party/host?game=<id>
const QUIZ = { href: '/party/quiz', title: 'ศึกชิงเจ้ายุทธภพแห่งปัญญา', tagline: 'กระดานคะแนน 20 หมวด 3 ระดับ 100 200 300 คะแนน · MC ถือเฉลย เพื่อนดูคำถามบนจอกลาง', icon: 'board', players: '2 ทีมขึ้นไป' }

// working title: the name is still to be chosen
const KITCHEN = { href: '/party/kitchen', title: 'เกมครัว', tagline: 'ช่วยกันทำอาหารส่งลูกค้า จอกลางเป็นครัว 3 มิติ มือถือ iPhone เป็นจอย', icon: 'utensils', players: '1–4 คน' }

export default function PartyPage() {
  const games = [QUIZ, KITCHEN, ...BG_CATALOG.map(g => ({ ...g, href: '/party/host?game=' + g.id }))]
  return (
    <div className="party-home">
      <div className="page-head party-head">
        <div className="grow">
          <h1 className="h1">เล่นพร้อมกัน</h1>
          <p className="muted">เลือกเกม แล้วเปิดห้องบนจอกลาง เพื่อนสแกน QR เข้าด้วยมือถือ</p>
        </div>
        <Link href="/party/join" className="btn btn-sec party-join-btn"><Icon name="phone" size={16} />เข้าห้องด้วยรหัส</Link>
      </div>
      <div className="party-pick">
        {games.map(g => {
          const soon = 'soon' in g && g.soon
          const body = (
            <>
              <div className="gc-top">
                <span className="ic-tile" style={{ background: soon ? 'var(--surface-2)' : 'var(--accent)' }}><Icon name={g.icon} size={24} /></span>
                {soon ? <span className="tag"><Icon name="lock" size={12} /> เร็วๆ นี้</span> : <span className="tag"><Icon name="users" size={12} /> {g.players}</span>}
              </div>
              <div>
                <b>{g.title}</b>
                <p>{g.tagline}</p>
              </div>
            </>
          )
          return soon
            ? <div key={g.href} className="game-card soon" aria-disabled="true">{body}</div>
            : <Link key={g.href} href={g.href} className="game-card">{body}</Link>
        })}
      </div>
    </div>
  )
}
