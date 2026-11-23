import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'

/* Lightweight anti-cheat for token claims (no database needed).
   - A match_token is signed by the server when a match starts: it carries the game, number of questions, start time and a one-time id.
   - A claim is accepted once, only if the signature is valid, the score does not exceed the maximum, and the match took a believable time.
   - The wallet lives in a signed httpOnly cookie, so editing localStorage or the cookie value does nothing.
   Limits: answers are still checked in the browser, so a determined cheater can claim a perfect score for a match that took long enough.
   Real protection needs the server to serve the questions and check the answers (Supabase, later). */

const DIR = path.join(process.cwd(), '.data')

function secret(): string {
  const env = process.env.TK_SECRET || process.env.LL_SECRET // LL_ names still work until the host is updated
  if (env) return env
  const f = path.join(DIR, 'secret.key')
  try {
    return fs.readFileSync(f, 'utf8').trim()
  } catch {
    const s = crypto.randomBytes(32).toString('hex')
    try { fs.mkdirSync(DIR, { recursive: true }); fs.writeFileSync(f, s) } catch {}
    return s
  }
}
let KEY: string | null = null
const key = () => (KEY ??= secret())

const b64 = (b: Buffer | string) => Buffer.from(b).toString('base64url')

export function sign(payload: object): string {
  const body = b64(JSON.stringify(payload))
  const sig = crypto.createHmac('sha256', key()).update(body).digest('base64url')
  return body + '.' + sig
}
export function verify<T = any>(token: string | undefined | null): T | null {
  if (!token || typeof token !== 'string') return null
  const [body, sig] = token.split('.')
  if (!body || !sig) return null
  const want = crypto.createHmac('sha256', key()).update(body).digest('base64url')
  const a = Buffer.from(sig), b = Buffer.from(want)
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null
  try { return JSON.parse(Buffer.from(body, 'base64url').toString('utf8')) as T } catch { return null }
}

export const newId = () => crypto.randomBytes(12).toString('hex')

/* one-time use of match ids */
const mem = new Map<string, number>()
const FILE = path.join(DIR, 'used-matches.json')
let loaded = false
function load() {
  if (loaded) return
  loaded = true
  try { for (const [k, v] of Object.entries(JSON.parse(fs.readFileSync(FILE, 'utf8')) as Record<string, number>)) mem.set(k, v) } catch {}
}
function persist() {
  try { fs.mkdirSync(DIR, { recursive: true }); fs.writeFileSync(FILE, JSON.stringify(Object.fromEntries(mem))) } catch {}
}
/* Redis (Upstash / Vercel KV REST) when configured, so one-time ids survive serverless. Falls back to the local file. */
const REDIS_URL = process.env.UPSTASH_REDIS_REST_URL ?? process.env.KV_REST_API_URL
const REDIS_TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN ?? process.env.KV_REST_API_TOKEN

async function claimRedis(id: string, expiresAt: number): Promise<boolean> {
  const ttl = Math.max(1000, expiresAt - Date.now() + 60_000)
  const res = await fetch(REDIS_URL!, {
    method: 'POST',
    headers: { Authorization: `Bearer ${REDIS_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(['SET', 'll:m:' + id, '1', 'NX', 'PX', String(ttl)]),
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('redis ' + res.status)
  const data = (await res.json()) as { result: string | null }
  return data.result === 'OK'
}

/** returns false when the id was already used */
export async function claimOnce(id: string, expiresAt: number): Promise<boolean> {
  if (REDIS_URL && REDIS_TOKEN) return claimRedis(id, expiresAt)
  return claimLocal(id, expiresAt)
}

function claimLocal(id: string, expiresAt: number): boolean {
  load()
  const now = Date.now()
  for (const [k, v] of mem) if (v < now) mem.delete(k)
  if (mem.has(id)) return false
  mem.set(id, expiresAt)
  persist()
  return true
}

/* claim rate limit per wallet cookie */
const hits = new Map<string, number[]>()
export function rateLimited(who: string, max = 12, windowMs = 60_000): boolean {
  const now = Date.now()
  const arr = (hits.get(who) ?? []).filter(t => now - t < windowMs)
  if (arr.length >= max) { hits.set(who, arr); return true }
  arr.push(now)
  hits.set(who, arr)
  return false
}

export type Wallet = { b: number; t: number; d: string; e: number; ed: string; id: string }
export const emptyWallet = (): Wallet => ({ b: 0, t: 0, d: '', e: 0, ed: '', id: newId() })
export const COOKIE = 'tk_wallet'
export const OLD_COOKIE = 'll_wallet' // LenLearn era name, still read so old wallets carry over
/** raw signed wallet from the request cookies, new name first */
export function walletCookie(req: Request): string | null {
  const all = req.headers.get('cookie')?.split(/;\s*/) ?? []
  for (const name of [COOKIE, OLD_COOKIE]) {
    const c = all.find(x => x.startsWith(name + '='))
    if (c) return decodeURIComponent(c.slice(name.length + 1))
  }
  return null
}

/** today in Thailand time, as yyyymmdd */
export function bangkokDay(d = new Date()): string {
  const t = new Date(d.getTime() + 7 * 3600_000)
  return t.getUTCFullYear() * 10000 + (t.getUTCMonth() + 1) * 100 + t.getUTCDate() + ''
}
export const DAILY_CAP = Number(process.env.TK_DAILY_CAP ?? process.env.LL_DAILY_CAP ?? 300)
