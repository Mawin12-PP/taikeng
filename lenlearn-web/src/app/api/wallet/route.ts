import { NextResponse } from 'next/server'
import { COOKIE, Wallet, verify } from '@/lib/server/guard'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function GET(req: Request) {
  const raw = req.headers.get('cookie')?.split(/;\s*/).find(c => c.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1)
  const w = verify<Wallet>(raw ? decodeURIComponent(raw) : null)
  return NextResponse.json({ balance: w?.b ?? 0, total: w?.t ?? 0 })
}
