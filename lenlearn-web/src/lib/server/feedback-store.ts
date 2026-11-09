import fs from 'node:fs'
import path from 'node:path'

/* Feedback storage: Redis (Upstash / Vercel KV REST) when configured, else a local JSONL file for dev. */
const REDIS_URL = process.env.UPSTASH_REDIS_REST_URL ?? process.env.KV_REST_API_URL
const REDIS_TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN ?? process.env.KV_REST_API_TOKEN
const LIST = 'll:feedback'
const MAX_KEEP = 2000
const FILE = path.join(process.cwd(), '.data', 'feedback.jsonl')

export type FeedbackRecord = {
  id: string
  at: number
  kind: 'bug' | 'question' | 'idea' | 'other'
  message: string
  page: string
  question: null | {
    gameId: string
    gameTitle: string
    qid: string
    index: number
    total: number
    phase: string
    prompt: string
    text: string
    sub: string
    media: string
    inputType: string
    answer: string
    hintsUsed: number
  }
  device: { w: number; h: number; ua: string }
}

async function redis(cmd: (string | number)[]): Promise<any> {
  const res = await fetch(REDIS_URL!, {
    method: 'POST',
    headers: { Authorization: `Bearer ${REDIS_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmd),
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('redis ' + res.status)
  return (await res.json()).result
}

const hasRedis = () => Boolean(REDIS_URL && REDIS_TOKEN)

export async function saveFeedback(r: FeedbackRecord): Promise<void> {
  const line = JSON.stringify(r)
  if (hasRedis()) {
    await redis(['LPUSH', LIST, line])
    await redis(['LTRIM', LIST, 0, MAX_KEEP - 1])
    return
  }
  fs.mkdirSync(path.dirname(FILE), { recursive: true })
  fs.appendFileSync(FILE, line + '\n')
}

/** newest first */
export async function listFeedback(limit = 300): Promise<FeedbackRecord[]> {
  let lines: string[]
  if (hasRedis()) lines = ((await redis(['LRANGE', LIST, 0, limit - 1])) as string[]) ?? []
  else {
    try { lines = fs.readFileSync(FILE, 'utf8').split('\n').filter(Boolean).reverse().slice(0, limit) } catch { lines = [] }
  }
  const out: FeedbackRecord[] = []
  for (const l of lines) { try { out.push(JSON.parse(l)) } catch {} }
  return out
}

/* Owner review of a feedback item that Claude marked as fixed (src/lib/feedback-fixes.json). */
export type Review = { state: 'approved' | 'rejected'; at: number }
const REVIEW_HASH = 'll:feedback:review'
const REVIEW_FILE = path.join(process.cwd(), '.data', 'feedback-review.json')

function readReviewFile(): Record<string, Review> {
  try { return JSON.parse(fs.readFileSync(REVIEW_FILE, 'utf8')) } catch { return {} }
}

export async function listReviews(): Promise<Record<string, Review>> {
  if (!hasRedis()) return readReviewFile()
  const flat = ((await redis(['HGETALL', REVIEW_HASH])) as string[]) ?? []
  const out: Record<string, Review> = {}
  for (let i = 0; i + 1 < flat.length; i += 2) { try { out[flat[i]] = JSON.parse(flat[i + 1]) } catch {} }
  return out
}

/** state null clears the review (back to waiting for approval) */
export async function setReview(id: string, state: Review['state'] | null): Promise<void> {
  if (hasRedis()) {
    if (state) await redis(['HSET', REVIEW_HASH, id, JSON.stringify({ state, at: Date.now() })])
    else await redis(['HDEL', REVIEW_HASH, id])
    return
  }
  const all = readReviewFile()
  if (state) all[id] = { state, at: Date.now() }
  else delete all[id]
  fs.mkdirSync(path.dirname(REVIEW_FILE), { recursive: true })
  fs.writeFileSync(REVIEW_FILE, JSON.stringify(all))
}

/** per-IP rate limit; Redis when available so it holds across serverless instances */
const mem = new Map<string, number[]>()
export async function feedbackRateLimited(who: string, max = 5, windowSec = 60): Promise<boolean> {
  if (hasRedis()) {
    try {
      const k = 'll:fbrl:' + who
      const n = Number(await redis(['INCR', k]))
      if (n === 1) await redis(['EXPIRE', k, windowSec])
      return n > max
    } catch { /* fall through to memory */ }
  }
  const now = Date.now()
  const arr = (mem.get(who) ?? []).filter(t => now - t < windowSec * 1000)
  if (arr.length >= max) { mem.set(who, arr); return true }
  arr.push(now)
  mem.set(who, arr)
  return false
}
