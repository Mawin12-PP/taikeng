import fs from 'node:fs'
import path from 'node:path'
import { NextResponse } from 'next/server'
import { COOKIE, DAILY_CAP, Wallet, claimOnce, emptyWallet, rateLimited, sign, verify, walletCookie } from '@/lib/server/guard'
import { addCoins, claimCheck, readPuzzle } from '@/lib/server/sudoku'
import { todayBkk } from '@/lib/sudoku/catalog'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

const readJson = (file: string) => JSON.parse(fs.readFileSync(path.join(process.cwd(), 'public/data/sudoku', file), 'utf8'))

export async function POST(req: Request) {
  let body: any
  try { body = await req.json() } catch { return NextResponse.json({ error: 'bad request' }, { status: 400 }) }
  const wallet = verify<Wallet>(walletCookie(req)) ?? emptyWallet()
  if (rateLimited(wallet.id)) return NextResponse.json({ error: 'too many claims' }, { status: 429 })
  const token = verify<{ g: string; k: string; t0: number; exp: number }>(body?.token)
  const c = claimCheck({ token: token?.g === 'sudoku' ? token : null, grid: String(body?.grid ?? ''), now: Date.now(), puzzle: token ? readPuzzle(token.k, readJson) : null })
  if (!c.ok) return NextResponse.json({ error: c.error }, { status: c.status })
  let fresh: boolean
  try { fresh = await claimOnce('sudoku:' + wallet.id + ':' + token!.k, token!.exp) } catch { return NextResponse.json({ error: 'storage unavailable' }, { status: 503 }) }
  if (!fresh) return NextResponse.json({ error: 'already claimed' }, { status: 409 })
  const { wallet: w, gained } = addCoins(wallet, c.reward, todayBkk().replaceAll('-', ''), DAILY_CAP)
  const res = NextResponse.json({ coins: gained, capped: gained < c.reward, wallet: { balance: w.b, total: w.t } })
  res.cookies.set(COOKIE, sign(w), { httpOnly: true, sameSite: 'lax', path: '/', maxAge: 60 * 60 * 24 * 365, secure: req.headers.get('x-forwarded-proto') === 'https' })
  return res
}
