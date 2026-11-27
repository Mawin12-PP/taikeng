import { NextResponse } from 'next/server'
import { newId, sign } from '@/lib/server/guard'
import { startCheck } from '@/lib/server/sudoku'
import { todayBkk } from '@/lib/sudoku/catalog'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }
  const k = String(body?.key ?? '')
  const c = startCheck(k, todayBkk())
  if (!c.ok) return NextResponse.json({ error: c.error }, { status: c.status })
  const t0 = Date.now()
  return NextResponse.json({ token: sign({ g: 'sudoku', k, t0, exp: t0 + 7 * 86_400_000, id: newId() }) })
}
