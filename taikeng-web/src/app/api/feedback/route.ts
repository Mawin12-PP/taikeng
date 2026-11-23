import { NextResponse } from 'next/server'
import { newId } from '@/lib/server/guard'
import { FeedbackRecord, feedbackRateLimited, saveFeedback } from '@/lib/server/feedback-store'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

const KINDS = ['bug', 'question', 'idea', 'other'] as const
const s = (v: unknown, max: number) => (typeof v === 'string' ? v.slice(0, max) : '')
const n = (v: unknown) => (Number.isFinite(Number(v)) ? Math.round(Number(v)) : 0)

export async function POST(req: Request) {
  const raw = await req.text()
  if (raw.length > 8000) return NextResponse.json({ error: 'too large' }, { status: 413 })
  let body: any
  try { body = JSON.parse(raw) } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }

  const message = s(body?.message, 1000).trim()
  if (message.length < 3) return NextResponse.json({ error: 'message too short' }, { status: 400 })

  const ip = (req.headers.get('x-forwarded-for') ?? 'local').split(',')[0].trim()
  if (await feedbackRateLimited(ip)) return NextResponse.json({ error: 'too many' }, { status: 429 })

  const q = body?.question
  const rec: FeedbackRecord = {
    id: newId(),
    at: Date.now(),
    kind: KINDS.includes(body?.kind) ? body.kind : 'other',
    message,
    page: s(body?.page, 300),
    question: q && typeof q === 'object'
      ? {
          gameId: s(q.gameId, 60), gameTitle: s(q.gameTitle, 80), qid: s(q.qid, 120),
          index: n(q.index), total: n(q.total), phase: s(q.phase, 20),
          prompt: s(q.prompt, 300), text: s(q.text, 300), sub: s(q.sub, 300), media: s(q.media, 300),
          inputType: s(q.inputType, 20), answer: s(q.answer, 200), hintsUsed: n(q.hintsUsed),
        }
      : null,
    device: { w: n(body?.device?.w), h: n(body?.device?.h), ua: s(body?.device?.ua, 200) },
  }
  try { await saveFeedback(rec) } catch { return NextResponse.json({ error: 'storage unavailable' }, { status: 503 }) }
  return NextResponse.json({ ok: true })
}
