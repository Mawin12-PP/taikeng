'use client'
// Party mode: one phone is the MC (holds the answers), one shared screen shows the question.
// The MC is the only source of truth; it broadcasts a public state that never contains the answer
// until the question is revealed.
import { createClient, type RealtimeChannel, type SupabaseClient } from '@supabase/supabase-js'

/* ---------- question bank (public/party/trivia.json) ---------- */
export const LEVELS = [
  { key: 'easy', label: 'ง่าย', points: 100 },
  { key: 'medium', label: 'กลาง', points: 200 },
  { key: 'hard', label: 'ยาก', points: 300 },
] as const
export type LevelKey = (typeof LEVELS)[number]['key']
export type BankQ = { id: string; q: string; a: string; note?: string }
export type BankCat = { id: string; title: string; icon: string; levels: Record<LevelKey, BankQ[]> }

let bank: Promise<BankCat[]> | null = null
export function loadBank(): Promise<BankCat[]> {
  bank ??= fetch('/party/trivia.json')
    .then(r => { if (!r.ok) throw new Error('โหลดคลังคำถามไม่สำเร็จ'); return r.json() })
    .then((d: { categories: any[] }) => d.categories.map(c => ({
      id: c.id, title: c.title, icon: c.icon,
      levels: Object.fromEntries(LEVELS.map(l => [l.key, (c[l.key] as string[][]).map(([q, a, note], i) => ({ id: c.id + '.' + l.key + '.' + i, q, a, note }))])) as Record<LevelKey, BankQ[]>,
    })))
  bank.catch(() => { bank = null })
  return bank
}

export type PartyRole = 'mc' | 'screen'

/* ---------- shared state the MC sends to the screen ---------- */
export type Team = { name: string; score: number }
export type PubCell = { points: number; done: boolean; winner?: number } // winner -1: nobody got it
export type PubCat = { id: string; title: string; icon: string; cells: PubCell[] } // cells in LEVELS order

export type PubState = {
  v: 2
  phase: 'lobby' | 'board' | 'question' | 'reveal' | 'end'
  board: PubCat[]
  cur?: { cat: number; level: number; text: string } // the open question, never with its answer
  answer?: { answer: string; note?: string } // only while phase is reveal
  winner?: number
  teams: Team[]
}

type Handler = (payload: any) => void

export type PartyRoom = {
  send: (event: string, payload: unknown) => void
  on: (event: string, cb: Handler) => void
  onPeers: (cb: (others: number) => void) => void // devices of the other role in the room
  close: () => void
  live: boolean // false: local test mode, works only between tabs of this browser
}

const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ' // no I or O, easy to read out loud
export const newRoomCode = () => Array.from({ length: 4 }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('')
export const cleanCode = (s: string) => s.toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4)

let client: SupabaseClient | null = null
function supa() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
  if (!url || !key) return null
  if (!client) client = createClient(url, key, { auth: { persistSession: false } })
  return client
}
export const partyLive = () => !!(process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY)

export function joinRoom(code: string, role: PartyRole): PartyRoom {
  const handlers = new Map<string, Handler[]>()
  let peersCb: (n: number) => void = () => {}
  const fire = (event: string, payload: any) => handlers.get(event)?.forEach(h => h(payload))
  const on = (event: string, cb: Handler) => handlers.set(event, [...(handlers.get(event) ?? []), cb])
  const other: PartyRole = role === 'mc' ? 'screen' : 'mc'
  const sb = supa()

  if (sb) {
    const me = role + '-' + Math.random().toString(36).slice(2, 8)
    const ch: RealtimeChannel = sb.channel('party-' + code, { config: { broadcast: { self: false }, presence: { key: me } } })
    const queue: [string, unknown][] = []
    let ready = false
    ch.on('broadcast', { event: '*' }, m => fire(m.event, m.payload))
    ch.on('presence', { event: 'sync' }, () => {
      const st = ch.presenceState<{ role: PartyRole }>()
      peersCb(Object.values(st).filter(list => list.some(p => p.role === other)).length)
    })
    ch.subscribe(status => {
      if (status !== 'SUBSCRIBED') return
      ready = true
      ch.track({ role })
      queue.splice(0).forEach(([e, p]) => ch.send({ type: 'broadcast', event: e, payload: p }))
      fire('_ready', null)
    })
    return {
      live: true,
      send: (event, payload) => { if (ready) ch.send({ type: 'broadcast', event, payload }); else queue.push([event, payload]) },
      on,
      onPeers: cb => { peersCb = cb },
      close: () => { ch.untrack(); sb.removeChannel(ch) },
    }
  }

  // local test mode: BroadcastChannel only reaches other tabs of the same browser
  const bc = new BroadcastChannel('tk-party-' + code)
  const seen = new Map<string, number>()
  const id = Math.random().toString(36).slice(2, 8)
  bc.onmessage = e => {
    const { event, payload, from, fromRole } = e.data ?? {}
    if (fromRole === other) {
      seen.set(from, Date.now())
      peersCb([...seen.values()].filter(t => Date.now() - t < 6000).length)
    }
    if (event !== '_ping') fire(event, payload)
  }
  const post = (event: string, payload: unknown) => bc.postMessage({ event, payload, from: id, fromRole: role })
  const ping = setInterval(() => {
    post('_ping', null)
    peersCb([...seen.values()].filter(t => Date.now() - t < 6000).length)
  }, 2000)
  post('_ping', null)
  setTimeout(() => fire('_ready', null), 0)
  return {
    live: false,
    send: post,
    on,
    onPeers: cb => { peersCb = cb },
    close: () => { clearInterval(ping); bc.close() },
  }
}
