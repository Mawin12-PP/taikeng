import { NextResponse } from 'next/server'
import { COOKIE, Wallet, newId, rateLimited, sign, verify } from '@/lib/server/guard'
import { rewardById } from '@/lib/rewards'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'คำขอไม่ถูกต้อง' }, { status: 400 }) }

  const reward = typeof body?.rewardId === 'string' ? rewardById(body.rewardId) : undefined
  if (!reward) return NextResponse.json({ error: 'ไม่พบรางวัลนี้' }, { status: 400 })

  const raw = req.headers.get('cookie')?.split(/;\s*/).find(c => c.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1)
  const wallet = verify<Wallet>(raw ? decodeURIComponent(raw) : null)
  if (!wallet) return NextResponse.json({ error: 'Token ไม่พอ' }, { status: 400 })
  if (rateLimited('redeem:' + wallet.id, 10)) return NextResponse.json({ error: 'กดถี่เกินไป ลองใหม่อีกครั้ง' }, { status: 429 })

  if (wallet.b < reward.cost) {
    return NextResponse.json({ error: 'Token ไม่พอ (ต้องการ ' + reward.cost + ' Token)' }, { status: 400 })
  }

  wallet.b -= reward.cost
  const code = 'TK-' + newId().slice(0, 6).toUpperCase()
  const voucher = { code, rewardId: reward.id, title: reward.title, emoji: reward.emoji, cost: reward.cost, at: Date.now() }

  const res = NextResponse.json({
    ok: true,
    voucher,
    wallet: { balance: wallet.b, total: wallet.t },
  })
  res.cookies.set(COOKIE, sign(wallet), {
    httpOnly: true,
    sameSite: 'lax',
    path: '/',
    maxAge: 60 * 60 * 24 * 365,
    secure: req.headers.get('x-forwarded-proto') === 'https',
  })
  return res
}
