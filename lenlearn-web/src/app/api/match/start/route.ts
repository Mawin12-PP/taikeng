import { NextResponse } from 'next/server'
import { bangkokDay, newId, sign } from '@/lib/server/guard'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }
  const game = String(body?.game ?? '')
  const n = Number(body?.n)
  if (!/^[a-z0-9-]{3,40}$/.test(game) || ![5, 10, 20].includes(n)) return NextResponse.json({ error: 'bad match' }, { status: 400 })
  const now = Date.now()
  const token = sign({
    g: game,
    n,
    t0: now,
    exp: now + 3 * 3600_000,
    id: newId(),
    dl: body?.daily ? bangkokDay() : null,
  })
  return NextResponse.json({ token })
}
