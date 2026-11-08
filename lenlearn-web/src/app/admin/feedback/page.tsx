import crypto from 'node:crypto'
import { notFound } from 'next/navigation'
import { listFeedback } from '@/lib/server/feedback-store'

export const dynamic = 'force-dynamic'
export const metadata = { title: 'Feedback · LenLearn', robots: { index: false, follow: false } }

const KIND: Record<string, string> = { bug: 'บัค', question: 'คำถามผิด', idea: 'ข้อเสนอแนะ', other: 'อื่นๆ' }

function same(a: string, b: string) {
  const x = Buffer.from(a), y = Buffer.from(b)
  return x.length === y.length && crypto.timingSafeEqual(x, y)
}

export default async function FeedbackAdmin({ searchParams }: { searchParams: Promise<{ key?: string; kind?: string; game?: string }> }) {
  const sp = await searchParams
  const admin = process.env.LL_ADMIN_KEY
  if (!admin || !sp.key || !same(sp.key, admin)) notFound()

  const all = await listFeedback(500)
  const games = [...new Set(all.map(f => f.question?.gameId).filter(Boolean) as string[])].sort()
  const items = all.filter(f => (!sp.kind || f.kind === sp.kind) && (!sp.game || f.question?.gameId === sp.game))
  const href = (o: { kind?: string; game?: string }) => {
    const p = new URLSearchParams({ key: sp.key! })
    if (o.kind) p.set('kind', o.kind)
    if (o.game) p.set('game', o.game)
    return '/admin/feedback?' + p.toString()
  }

  return (
    <main className="page wrap fb-admin">
      <h1 className="h2">Feedback ({items.length}{items.length !== all.length ? ' จาก ' + all.length : ''})</h1>
      <div className="chips" style={{ margin: '14px 0 6px' }}>
        <a className="chip" aria-pressed={!sp.kind} href={href({ game: sp.game })}>ทุกประเภท</a>
        {Object.entries(KIND).map(([k, l]) => <a key={k} className="chip" aria-pressed={sp.kind === k} href={href({ kind: k, game: sp.game })}>{l}</a>)}
      </div>
      {games.length > 0 && (
        <div className="chips" style={{ marginBottom: 18 }}>
          <a className="chip" aria-pressed={!sp.game} href={href({ kind: sp.kind })}>ทุกเกม</a>
          {games.map(g => <a key={g} className="chip" aria-pressed={sp.game === g} href={href({ kind: sp.kind, game: g })}>{g}</a>)}
        </div>
      )}
      {items.length === 0 && <p className="muted">ยังไม่มี feedback</p>}
      <div className="fb-list">
        {items.map(f => (
          <article key={f.id} className="fb-item">
            <header>
              <span className={'fb-tag ' + f.kind}>{KIND[f.kind] ?? f.kind}</span>
              <time className="muted mono">{new Date(f.at).toLocaleString('th-TH', { timeZone: 'Asia/Bangkok' })}</time>
            </header>
            <p className="fb-msg">{f.message}</p>
            <dl>
              <dt>หน้า</dt><dd><code>{f.page || '-'}</code></dd>
              {f.question && (
                <>
                  <dt>เกม</dt><dd>{f.question.gameTitle} <code>{f.question.gameId}</code> · ข้อ {f.question.index} / {f.question.total} · ใบ้ {f.question.hintsUsed}</dd>
                  <dt>โจทย์</dt><dd>{f.question.text || f.question.prompt}{f.question.sub ? ' · ' + f.question.sub : ''}</dd>
                  <dt>เฉลย</dt><dd>{f.question.answer}</dd>
                  <dt>รหัสข้อ</dt><dd><code>{f.question.qid}</code></dd>
                  {f.question.media && <><dt>สื่อ</dt><dd><code>{f.question.media}</code></dd></>}
                </>
              )}
              <dt>อุปกรณ์</dt><dd className="muted">{f.device.w}×{f.device.h} · {f.device.ua}</dd>
            </dl>
          </article>
        ))}
      </div>
    </main>
  )
}
