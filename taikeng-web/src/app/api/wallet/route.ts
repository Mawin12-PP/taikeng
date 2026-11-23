import { NextResponse } from 'next/server'
import { Wallet, verify, walletCookie } from '@/lib/server/guard'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function GET(req: Request) {
  const raw = walletCookie(req)
  const w = verify<Wallet>(raw)
  return NextResponse.json({ balance: w?.b ?? 0, total: w?.t ?? 0 })
}
