'use client'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { Icon } from '@/components/Icon'
import { CATS, GAMES, gameById } from '@/lib/games'
import type { Category } from '@/lib/types'
import { useBest, useRecents, useWallet } from '@/lib/store'
import { configToQuery } from '@/components/SetupSheet'
import { readSetup } from '@/lib/store'

export default function Home() {
  const router = useRouter()
  const [recents] = useRecents()
  const [wallet] = useWallet()
  const [best] = useBest()

  const resume = (id: string) => {
    const s = readSetup(id) ?? { filters: {}, n: 10, mode: 'solo' }
    router.push('/play/' + id + '?' + configToQuery({ game: id, ...s }))
  }
  const top = Object.entries(best).sort((a, b) => b[1] - a[1]).slice(0, 3)
  const live = GAMES.filter(g => g.status === 'live').length

  return (
    <div className="stack">
      <div className="home-grid">
        <div className="stack" style={{ gap: 32 }}>
          <section aria-labelledby="resume-t">
            <div className="sec-h"><h2 className="h3" id="resume-t">เล่นต่อ</h2><Link href="/games">ดูทุกเกม</Link></div>
            {recents.length === 0 ? (
              <div className="card muted">ยังไม่มีเกมที่เล่นล่าสุด เลือกเกมจากหมวดด้านล่างเพื่อเริ่มได้เลย</div>
            ) : (
              <div className="hscroll">
                {recents.map(r => {
                  const g = gameById(r.game)
                  if (!g) return null
                  const c = CATS[g.category]
                  return (
                    <button key={r.game} className="game-card" onClick={() => resume(r.game)}>
                      <div className="gc-top"><span className="ic-tile" style={{ background: c.tint, color: c.color }}><Icon name={g.icon} size={22} /></span>{best[g.id] != null && <span className="tag best">สูงสุด {best[g.id]}</span>}</div>
                      <div><b>{g.title}</b><p>{c.title}</p></div>
                    </button>
                  )
                })}
              </div>
            )}
          </section>

          <section aria-labelledby="cats-t">
            <div className="sec-h"><h2 className="h3" id="cats-t">หมวดเกม</h2><span className="muted small">{live} เกมพร้อมเล่น</span></div>
            <div className="grid-cats">
              {(Object.keys(CATS) as Category[]).map(k => {
                const c = CATS[k]
                const gs = GAMES.filter(g => g.category === k)
                const n = gs.filter(g => g.status === 'live').length
                return (
                  <Link key={k} href={'/games/' + k} className="cat-card">
                    <span className="ic-tile" style={{ background: c.tint, color: c.color }}><Icon name={c.icon} size={22} /></span>
                    <span><b>{c.title}</b><small>{n > 0 ? n + ' เกม' : 'เร็วๆ นี้'} · {c.blurb}</small></span>
                  </Link>
                )
              })}
            </div>
          </section>
        </div>

        <aside className="stack" style={{ gap: 12 }}>
          <div className="card side-card">
            <span className="eyebrow">กระเป๋าของฉัน</span>
            <span className="big-num"><Icon name="coins" size={22} />{wallet.balance}</span>
            <p className="muted small">ได้รับทั้งหมด {wallet.total} Token · 10 คะแนน = 1 Token</p>
          </div>
          <div className="card side-card">
            <span className="eyebrow">คะแนนสูงสุดของฉัน</span>
            {top.length === 0 ? <p className="muted small">เล่นให้จบแมตช์เพื่อบันทึกคะแนนสูงสุด</p> : top.map(([id, s]) => (
              <div className="lb-row" key={id}><span>{gameById(id)?.title ?? id}</span><b className="mono">{s}</b></div>
            ))}
          </div>
        </aside>
      </div>
    </div>
  )
}
