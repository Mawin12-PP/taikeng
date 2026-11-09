import crypto from 'node:crypto'
import { notFound } from 'next/navigation'
import { listFeedback, listReviews } from '@/lib/server/feedback-store'
import FIXES from '@/lib/feedback-fixes.json'
import { reviewFeedback } from './actions'

export const dynamic = 'force-dynamic'
export const metadata = { title: 'Feedback · LenLearn', robots: { index: false, follow: false } }

const KIND: Record<string, string> = { bug: 'บัค', question: 'คำถามผิด', idea: 'ข้อเสนอแนะ', other: 'อื่นๆ' }
type Status = 'open' | 'fixed' | 'approved' | 'rejected'
const STATUS: Record<Status, string> = { open: 'ยังไม่แก้', fixed: 'แก้แล้ว รอตรวจ', approved: 'อนุมัติแล้ว', rejected: 'ไม่ผ่าน ต้องแก้ใหม่' }

function same(a: string, b: string) {
  const x = Buffer.from(a), y = Buffer.from(b)
  return x.length === y.length && crypto.timingSafeEqual(x, y)
}

export default async function FeedbackAdmin({ searchParams }: { searchParams: Promise<{ key?: string; kind?: string; game?: string; status?: string }> }) {
  const sp = await searchParams
  const admin = process.env.LL_ADMIN_KEY
  if (!admin || !sp.key || !same(sp.key, admin)) notFound()

  const [all, reviews] = await Promise.all([listFeedback(500), listReviews()])
  const fixes = FIXES as Record<string, { note: string; at: number }>
  const statusOf = (id: string): Status => {
    const fix = fixes[id]
    if (!fix) return 'open'
    const r = reviews[id]
    return r && r.at > fix.at ? r.state : 'fixed'
  }
  const games = [...new Set(all.map(f => f.question?.gameId).filter(Boolean) as string[])].sort()
  const items = all.filter(f => (!sp.kind || f.kind === sp.kind) && (!sp.game || f.question?.gameId === sp.game) && (!sp.status || statusOf(f.id) === sp.status))
  const href = (o: { kind?: string; game?: string; status?: string }) => {
    const p = new URLSearchParams({ key: sp.key! })
    if (o.kind) p.set('kind', o.kind)
    if (o.game) p.set('game', o.game)
    if (o.status) p.set('status', o.status)
    return '/admin/feedback?' + p.toString()
  }
  const count = (s: Status) => all.filter(f => statusOf(f.id) === s).length

  return (
    <main className="page wrap fb-admin">
      <h1 className="h2">Feedback ({items.length}{items.length !== all.length ? ' จาก ' + all.length : ''})</h1>
      <div className="chips" style={{ margin: '14px 0 6px' }}>
        <a className="chip" aria-pressed={!sp.status} href={href({ kind: sp.kind, game: sp.game })}>ทุกสถานะ</a>
        {(Object.keys(STATUS) as Status[]).map(s => <a key={s} className="chip" aria-pressed={sp.status === s} href={href({ kind: sp.kind, game: sp.game, status: s })}>{STATUS[s]} <em>{count(s)}</em></a>)}
      </div>
      <div className="chips" style={{ margin: '0 0 6px' }}>
        <a className="chip" aria-pressed={!sp.kind} href={href({ game: sp.game, status: sp.status })}>ทุกประเภท</a>
        {Object.entries(KIND).map(([k, l]) => <a key={k} className="chip" aria-pressed={sp.kind === k} href={href({ kind: k, game: sp.game, status: sp.status })}>{l}</a>)}
      </div>
      {games.length > 0 && (
        <div className="chips" style={{ marginBottom: 18 }}>
          <a className="chip" aria-pressed={!sp.game} href={href({ kind: sp.kind, status: sp.status })}>ทุกเกม</a>
          {games.map(g => <a key={g} className="chip" aria-pressed={sp.game === g} href={href({ kind: sp.kind, game: g, status: sp.status })}>{g}</a>)}
        </div>
      )}
      {items.length === 0 && <p className="muted">ยังไม่มี feedback</p>}
      <div className="fb-list">
        {items.map(f => {
          const st = statusOf(f.id)
          const fix = fixes[f.id]
          const act = (state: string, label: string, cls = 'btn') => (
            <form action={reviewFeedback}>
              <input type="hidden" name="key" value={sp.key} />
              <input type="hidden" name="id" value={f.id} />
              <input type="hidden" name="state" value={state} />
              <button type="submit" className={cls}>{label}</button>
            </form>
          )
          return (
          <article key={f.id} className={'fb-item st-' + st}>
            <header>
              <span className="fb-tags">
                <span className={'fb-tag ' + f.kind}>{KIND[f.kind] ?? f.kind}</span>
                <span className={'fb-st ' + st}>{STATUS[st]}</span>
              </span>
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
            {fix && (
              <div className="fb-fix">
                <p><strong>Claude แก้แล้ว:</strong> {fix.note}</p>
                <div className="fb-actions">
                  {st !== 'approved' && act('approved', 'อนุมัติ', 'btn btn-pri')}
                  {st === 'fixed' && act('rejected', 'ไม่ผ่าน')}
                  {(st === 'approved' || st === 'rejected') && act('clear', 'ยกเลิกการตัดสิน')}
                </div>
              </div>
            )}
          </article>
          )
        })}
      </div>
    </main>
  )
}
