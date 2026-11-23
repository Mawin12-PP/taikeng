'use client'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { Icon } from '@/components/Icon'
import { Drips, Sparkle, tileStyle } from '@/components/Deco'
import { CATS, gameById } from '@/lib/games'
import { useBest, useRecents, useStats, useWallet, readSetup, streakOf } from '@/lib/store'
import { configToQuery } from '@/components/SetupSheet'

const ago = (t: number) => {
  const m = Math.max(0, Math.round((Date.now() - t) / 60000))
  if (m < 1) return 'เมื่อกี้'
  if (m < 60) return m + ' นาทีที่แล้ว'
  const h = Math.round(m / 60)
  return h < 24 ? h + ' ชม.ที่แล้ว' : Math.round(h / 24) + ' วันที่แล้ว'
}
const mins = (ms: number) => (ms < 3600000 ? Math.round(ms / 60000) + ' นาที' : (ms / 3600000).toFixed(1) + ' ชม.')

export default function Home() {
  const router = useRouter()
  const [recents] = useRecents()
  const [wallet] = useWallet()
  const [best] = useBest()
  const [st] = useStats()

  const resume = (id: string) => {
    const s = readSetup(id) ?? { filters: {}, n: 10, mode: 'solo' }
    router.push('/play/' + id + '?' + configToQuery({ game: id, ...s }))
  }
  const acc = st.questions ? Math.round((st.correct / st.questions) * 100) : 0
  const avg = st.max ? Math.round((st.score / st.max) * 100) : 0
  const fav = Object.entries(st.byGame).sort((a, b) => b[1] - a[1])[0]
  const top = Object.entries(best).sort((a, b) => b[1] - a[1])[0]
  const streak = streakOf(st.days)

  const tiles: { label: string; value: string; sub?: string }[] = [
    { label: 'แมตช์ที่เล่น', value: String(st.plays), sub: st.perfect ? 'เต็มทุกข้อ ' + st.perfect + ' ครั้ง' : undefined },
    { label: 'ตอบถูก', value: st.plays ? acc + '%' : '-', sub: st.questions ? st.correct + ' จาก ' + st.questions + ' ข้อ' : undefined },
    { label: 'คะแนนเฉลี่ย', value: st.plays ? avg + '%' : '-', sub: 'ของคะแนนเต็ม' },
    { label: 'เล่นติดต่อกัน', value: streak + ' วัน', sub: st.plays ? 'เวลาเล่นรวม ' + mins(st.ms) : undefined },
  ]

  return (
    <div className="home-one">
      <section className="card home-wallet" aria-label="กระเป๋าของฉัน">
        <Drips color="var(--blue)" shade="var(--blue-edge)" />
        <Sparkle size={24} style={{ right: 150, top: 14 }} />
        <Sparkle size={16} color="var(--mustard)" delay={1} style={{ left: '46%', top: 22 }} />
        <div>
          <span className="eyebrow">กระเป๋าของฉัน</span>
          <span className="big-num"><Icon name="coins" size={22} />{wallet.balance}</span>
        </div>
        <p className="muted small">ได้รับทั้งหมด {wallet.total} Token · 10 คะแนน = 1 Token</p>
        <Link className="btn btn-pri" href="/games">เล่นเกม</Link>
      </section>

      <section aria-label="สถิติการเล่น">
        <div className="sec-h"><h2 className="h3">สถิติการเล่น</h2></div>
        <div className="stat-tiles">
          {tiles.map(t => (
            <div className="card stat-tile" key={t.label}>
              <small>{t.label}</small><b className="mono">{t.value}</b>{t.sub && <small className="muted">{t.sub}</small>}
            </div>
          ))}
        </div>
        {(fav || top) && (
          <div className="home-facts">
            {fav && gameById(fav[0]) && <span><Icon name="game" size={14} />เกมที่เล่นบ่อยสุด <b>{gameById(fav[0])!.title}</b> ({fav[1]} ครั้ง)</span>}
            {top && gameById(top[0]) && <span><Icon name="trophy" size={14} />คะแนนสูงสุด <b>{gameById(top[0])!.title}</b> {top[1]}</span>}
          </div>
        )}
      </section>

      <section aria-label="เกมที่เล่นล่าสุด">
        <div className="sec-h"><h2 className="h3">เล่นล่าสุด</h2><Link href="/games">ดูทุกเกม</Link></div>
        {recents.length === 0 ? (
          <div className="card muted">ยังไม่มีเกมที่เล่น กดปุ่มเล่นเกม เพื่อเริ่มได้เลย</div>
        ) : (
          <div className="recent-list">
            {recents.slice(0, 4).map(r => {
              const g = gameById(r.game)
              if (!g) return null
              const c = CATS[g.category]
              return (
                <button key={r.game} className="recent-row" onClick={() => resume(r.game)}>
                  <span className="ic-tile" style={tileStyle(c)}><Icon name={g.icon} size={20} /></span>
                  <span className="rr-t"><b>{g.title}</b><small className="muted">{ago(r.at)}{r.score != null ? ' · ล่าสุด ' + r.score + (r.max ? '/' + r.max : '') : ''}</small></span>
                  <span className="rr-go"><Icon name="play" size={16} />เล่นอีก</span>
                </button>
              )
            })}
          </div>
        )}
      </section>
    </div>
  )
}
