'use client'
// Room transport for the board games: the shared screen is the host, every phone is a player.
// Supabase Realtime broadcast when configured, otherwise BroadcastChannel (tabs of one browser only).
import { createClient, type RealtimeChannel, type SupabaseClient } from '@supabase/supabase-js'

type Handler = (payload: any) => void

export type Net = {
  send: (event: string, payload: unknown) => void
  on: (event: string, cb: Handler) => void
  /** ids of devices currently in the room (presence), including this one */
  onPresence: (cb: (ids: string[]) => void) => void
  close: () => void
  live: boolean
}

let client: SupabaseClient | null = null
function supa() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
  if (!url || !key) return null
  if (!client) client = createClient(url, key, { auth: { persistSession: false }, realtime: { params: { eventsPerSecond: 20 } } })
  return client
}

const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ'
export const newRoomCode = () => Array.from({ length: 4 }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('')
export const cleanCode = (s: string) => s.toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4)

export function openNet(code: string, me: string): Net {
  const handlers = new Map<string, Handler[]>()
  let presenceCb: (ids: string[]) => void = () => {}
  const fire = (event: string, payload: any) => handlers.get(event)?.forEach(h => h(payload))
  const on = (event: string, cb: Handler) => handlers.set(event, [...(handlers.get(event) ?? []), cb])
  const sb = supa()

  if (sb) {
    const ch: RealtimeChannel = sb.channel('bg-' + code, { config: { broadcast: { self: false }, presence: { key: me } } })
    const queue: [string, unknown][] = []
    let ready = false
    ch.on('broadcast', { event: '*' }, m => fire(m.event, m.payload))
    ch.on('presence', { event: 'sync' }, () => presenceCb(Object.keys(ch.presenceState())))
    ch.subscribe(status => {
      if (status !== 'SUBSCRIBED') return
      ready = true
      ch.track({ id: me })
      queue.splice(0).forEach(([e, p]) => ch.send({ type: 'broadcast', event: e, payload: p }))
      fire('_ready', null)
    })
    return {
      live: true,
      send: (event, payload) => { if (ready) ch.send({ type: 'broadcast', event, payload }); else queue.push([event, payload]) },
      on,
      onPresence: cb => { presenceCb = cb },
      close: () => { ch.untrack(); sb.removeChannel(ch) },
    }
  }

  const bc = new BroadcastChannel('tk-bg-' + code)
  const seen = new Map<string, number>()
  const alive = () => [me, ...[...seen].filter(([, t]) => Date.now() - t < 6000).map(([id]) => id)]
  bc.onmessage = e => {
    const { event, payload, from } = e.data ?? {}
    if (from) seen.set(from, Date.now())
    if (event === '_bye') seen.delete(from)
    if (event !== '_ping' && event !== '_bye') fire(event, payload)
  }
  const post = (event: string, payload: unknown) => bc.postMessage({ event, payload, from: me })
  const ping = setInterval(() => { post('_ping', null); presenceCb(alive()) }, 2000)
  post('_ping', null)
  setTimeout(() => fire('_ready', null), 0)
  return {
    live: false,
    send: post,
    on,
    onPresence: cb => { presenceCb = cb },
    close: () => { clearInterval(ping); post('_bye', null); bc.close() },
  }
}
