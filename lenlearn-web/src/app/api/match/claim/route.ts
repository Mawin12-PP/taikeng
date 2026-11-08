import { NextResponse } from 'next/server'
import { COOKIE, DAILY_CAP, Wallet, bangkokDay, emptyWallet, rateLimited, sign, claimOnce, verify } from '@/lib/server/guard'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

const SECONDS_PER_QUESTION = 3 // nobody finishes a question faster than this on average

function readWallet(req: Request): Wallet {
  const raw = req.headers.get('cookie')?.split(/;\s*/).find(c => c.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1)
  return verify<Wallet>(raw ? decodeURIComponent(raw) : null) ?? emptyWallet()
}

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }
  const m = verify<{ g: string; n: number; t0: number; exp: number; id: string; dl: string | null }>(body?.token)
  if (!m) return NextResponse.json({ error: 'invalid token' }, { status: 400 })

  const wallet = readWallet(req)
  if (rateLimited(wallet.id)) return NextResponse.json({ error: 'too many claims' }, { status: 429 })

  const now = Date.now()
  if (now > m.exp) return NextResponse.json({ error: 'match expired' }, { status: 400 })

  const score = Number(body?.score)
  const max = m.n * 10
  if (!Number.isInteger(score) || score < 0 || score > max) return NextResponse.json({ error: 'score out of range' }, { status: 400 })
  if (now - m.t0 < m.n * SECONDS_PER_QUESTION * 1000) return NextResponse.json({ error: 'finished too fast' }, { status: 400 })
  let fresh: boolean
  try { fresh = await claimOnce(m.id, m.exp) } catch { return NextResponse.json({ error: 'storage unavailable' }, { status: 503 }) }
  if (!fresh) return NextResponse.json({ error: 'match already claimed' }, { status: 409 })

  const today = bangkokDay()
  const earned = Math.floor(score / 10)
  let bonus = 0
  if (m.dl && m.dl === today && wallet.d !== today) { bonus = 5; wallet.d = today }
  if (wallet.ed !== today) { wallet.ed = today; wallet.e = 0 }
  const room = Math.max(0, DAILY_CAP - wallet.e)
  const gain = Math.min(earned + bonus, room)
  wallet.e += gain
  wallet.b += gain
  wallet.t += gain

  const res = NextResponse.json({ tokens: Math.min(earned, gain), bonus: Math.max(0, gain - Math.min(earned, gain)), capped: gain < earned + bonus, wallet: { balance: wallet.b, total: wallet.t } })
  res.cookies.set(COOKIE, sign(wallet), { httpOnly: true, sameSite: 'lax', path: '/', maxAge: 60 * 60 * 24 * 365, secure: req.headers.get('x-forwarded-proto') === 'https' })
  return res
}
