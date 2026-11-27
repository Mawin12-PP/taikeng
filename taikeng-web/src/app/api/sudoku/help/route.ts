import { NextResponse } from 'next/server'
import { COOKIE, Wallet, rateLimited, sign, verify, walletCookie } from '@/lib/server/guard'
import { spendHelp } from '@/lib/server/sudoku'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }
  const wallet = verify<Wallet>(walletCookie(req))
  if (!wallet) return NextResponse.json({ error: 'not enough coins', need: 1 }, { status: 402 })
  if (rateLimited(wallet.id)) return NextResponse.json({ error: 'too many requests' }, { status: 429 })
  const r = spendHelp(wallet, String(body?.kind ?? ''))
  if (!r.ok) return NextResponse.json({ error: r.error, need: r.need }, { status: r.status })
  const res = NextResponse.json({ wallet: { balance: r.wallet.b, total: r.wallet.t } })
  res.cookies.set(COOKIE, sign(r.wallet), { httpOnly: true, sameSite: 'lax', path: '/', maxAge: 60 * 60 * 24 * 365, secure: req.headers.get('x-forwarded-proto') === 'https' })
  return res
}
