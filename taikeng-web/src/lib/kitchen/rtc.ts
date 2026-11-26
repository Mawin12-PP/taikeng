'use client'
// Low-latency link between the shared screen (host) and every phone (pad) for the kitchen game.
// Primary path: WebRTC DataChannel straight between the devices (free STUN only, no TURN).
// Supabase (via bg/net.ts) carries lobby + signaling, and is also the slow fallback path when a direct
// link cannot be made. Fallback sends are throttled so they stay inside the free Supabase quota.
import { openNet } from '@/lib/bg/net'

const ICE: RTCConfiguration = {
  iceServers: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }],
}

export type LinkMode = 'none' | 'rtc' | 'relay' // none: still connecting
export type PadEvent = { t: string; [k: string]: unknown }

const RELAY_AFTER_MS = 5000 // no direct link by then: use the Supabase fallback
const INPUT_MS = 33 // 30 per second on a direct link
const INPUT_RELAY_MS = 100 // 10 per second on the fallback
const KEEPALIVE_MS = 250 // resend unchanged input so the host knows the pad is alive
const HELLO_MS = 2000

const sendDc = (dc: RTCDataChannel | null, v: unknown) => {
  if (dc?.readyState !== 'open') return false
  dc.send(JSON.stringify(v))
  return true
}
const parse = (d: unknown) => { try { return JSON.parse(String(d)) } catch { return null } }

/* ---------------- host (shared screen) ---------------- */

const CONNECT_GRACE_MS = 8000
type HostPeer = { pc: RTCPeerConnection; input: RTCDataChannel; events: RTCDataChannel; ice: RTCIceCandidateInit[]; ready: boolean; at: number }

export type KitchenHost = {
  onInput: (cb: (id: string, vx: number, vy: number, seq: number) => void) => void
  onEvent: (cb: (id: string, ev: PadEvent) => void) => void
  onLink: (cb: (id: string, mode: LinkMode) => void) => void
  onRtt: (cb: (id: string, ms: number) => void) => void
  sendTo: (id: string, ev: PadEvent) => void
  close: () => void
}

export function openKitchenHost(code: string): KitchenHost {
  const net = openNet(code, 'host')
  const peers = new Map<string, HostPeer>()
  const modes = new Map<string, LinkMode>()
  const lastSeq = new Map<string, number>()
  let inputCb: Parameters<KitchenHost['onInput']>[0] = () => {}
  let eventCb: Parameters<KitchenHost['onEvent']>[0] = () => {}
  let linkCb: Parameters<KitchenHost['onLink']>[0] = () => {}
  let rttCb: Parameters<KitchenHost['onRtt']>[0] = () => {}

  const setMode = (id: string, m: LinkMode) => {
    if (modes.get(id) === m) return
    modes.set(id, m)
    linkCb(id, m)
  }

  // one handler for messages from either path; replies go back on the path they came in on
  const handle = (id: string, m: any, via: 'rtc' | 'relay') => {
    if (!m || typeof m !== 'object') return
    if (via === 'relay') {
      if (modes.get(id) === 'rtc') return // direct link is up, ignore stragglers on the slow path
      setMode(id, 'relay')
    }
    if (m.k === 'i') {
      const s = Number(m.s)
      if (!(s > (lastSeq.get(id) ?? -1))) return // old or duplicate
      lastSeq.set(id, s)
      inputCb(id, Number(m.vx) || 0, Number(m.vy) || 0, s)
    } else if (m.k === 'e') {
      eventCb(id, m.ev)
    } else if (m.k === 'p') {
      if (typeof m.r === 'number') rttCb(id, m.r)
      if (via === 'rtc') sendDc(peers.get(id)?.events ?? null, { k: 'pong', t: m.t })
      else net.send('pong', { to: id, t: m.t })
    }
  }

  async function connect(id: string) {
    const old = peers.get(id)
    // the pad repeats its hello every 2 s until linked: do not tear down a link that is still being made
    if (old && ['new', 'connecting'].includes(old.pc.connectionState) && Date.now() - old.at < CONNECT_GRACE_MS) return
    old?.pc.close()
    const pc = new RTCPeerConnection(ICE)
    const input = pc.createDataChannel('input', { ordered: false, maxRetransmits: 0 })
    const events = pc.createDataChannel('events')
    const p: HostPeer = { pc, input, events, ice: [], ready: false, at: Date.now() }
    peers.set(id, p)
    for (const dc of [input, events]) dc.onmessage = e => handle(id, parse(e.data), 'rtc')
    events.onopen = () => setMode(id, 'rtc')
    pc.onicecandidate = e => { if (e.candidate) net.send('rtc-ice', { to: id, from: 'host', c: e.candidate.toJSON() }) }
    pc.onconnectionstatechange = () => {
      if (peers.get(id) !== p) return
      if (['failed', 'disconnected', 'closed'].includes(pc.connectionState)) setMode(id, 'none')
    }
    const offer = await pc.createOffer()
    await pc.setLocalDescription(offer)
    // plain object: a live RTCSessionDescription cannot go through BroadcastChannel's structured clone
    if (peers.get(id) === p) net.send('rtc-offer', { to: id, sdp: { type: offer.type, sdp: offer.sdp } })
  }

  net.on('rtc-hello', (m: { id: string }) => { if (m?.id) connect(m.id).catch(() => {}) })
  net.on('rtc-answer', async (m: { to: string; from: string; sdp: RTCSessionDescriptionInit }) => {
    const p = peers.get(m.from)
    if (m.to !== 'host' || !p || p.pc.signalingState !== 'have-local-offer') return
    try {
      await p.pc.setRemoteDescription(m.sdp)
      p.ready = true
      for (const c of p.ice.splice(0)) await p.pc.addIceCandidate(c).catch(() => {})
    } catch {}
  })
  net.on('rtc-ice', (m: { to: string; from: string; c: RTCIceCandidateInit }) => {
    const p = peers.get(m.from)
    if (m.to !== 'host' || !p) return
    if (p.ready) p.pc.addIceCandidate(m.c).catch(() => {})
    else p.ice.push(m.c)
  })
  net.on('in', (m: any) => { if (m?.id) handle(m.id, m, 'relay') })
  // a phone that typed this room code on the board game join page: tell it this room is the kitchen game
  net.on('join', (m: { id?: string }) => { if (m?.id) net.send('kitchen', { to: m.id }) })

  return {
    onInput: cb => { inputCb = cb },
    onEvent: cb => { eventCb = cb },
    onLink: cb => { linkCb = cb },
    onRtt: cb => { rttCb = cb },
    sendTo: (id, ev) => {
      if (!sendDc(peers.get(id)?.events ?? null, { k: 'ev', ev })) net.send('to', { to: id, ev })
    },
    close: () => { peers.forEach(p => p.pc.close()); peers.clear(); net.close() },
  }
}

/* ---------------- pad (phone) ---------------- */

export type KitchenPad = {
  setInput: (vx: number, vy: number) => void
  sendEvent: (ev: PadEvent) => void
  onEvent: (cb: (ev: PadEvent) => void) => void
  onMode: (cb: (m: LinkMode) => void) => void
  onRtt: (cb: (ms: number) => void) => void
  close: () => void
}

export function openKitchenPad(code: string, id: string): KitchenPad {
  const net = openNet(code, id)
  let pc: RTCPeerConnection | null = null
  let input: RTCDataChannel | null = null
  let events: RTCDataChannel | null = null
  const pendingIce: RTCIceCandidateInit[] = []
  let remoteSet = false
  let mode: LinkMode = 'none'
  let since = Date.now() // when we last had no direct link
  let seq = Math.floor(Date.now() / 10) // keeps growing across page reloads of the same pad id
  let vx = 0, vy = 0, sentVx = NaN, sentVy = NaN, lastSend = 0
  let rtt = -1
  let eventCb: (ev: PadEvent) => void = () => {}
  let modeCb: (m: LinkMode) => void = () => {}
  let rttCb: (ms: number) => void = () => {}

  const gotPong = (t: number) => { rtt = Math.round(performance.now() - t); rttCb(rtt) }
  const onDc = (e: MessageEvent) => {
    const m = parse(e.data)
    if (m?.k === 'pong') gotPong(m.t)
    else if (m?.k === 'ev') eventCb(m.ev)
  }

  net.on('rtc-offer', async (m: { to: string; sdp: RTCSessionDescriptionInit }) => {
    if (m.to !== id) return
    pc?.close()
    const mine = new RTCPeerConnection(ICE)
    pc = mine; input = null; events = null; remoteSet = false // pendingIce is kept: host candidates may arrive before the offer
    mine.ondatachannel = e => {
      const dc = e.channel
      dc.onmessage = onDc
      if (dc.label === 'input') input = dc
      else {
        events = dc
        dc.onclose = () => { if (pc === mine) since = Date.now() }
      }
    }
    mine.onicecandidate = e => { if (e.candidate) net.send('rtc-ice', { to: 'host', from: id, c: e.candidate.toJSON() }) }
    try {
      await mine.setRemoteDescription(m.sdp)
      remoteSet = true
      for (const c of pendingIce.splice(0)) await mine.addIceCandidate(c).catch(() => {})
      const answer = await mine.createAnswer()
      await mine.setLocalDescription(answer)
      net.send('rtc-answer', { to: 'host', from: id, sdp: { type: answer.type, sdp: answer.sdp } })
    } catch {}
  })
  net.on('rtc-ice', (m: { to: string; c: RTCIceCandidateInit }) => {
    if (m.to !== id) return
    if (pc && remoteSet) pc.addIceCandidate(m.c).catch(() => {})
    else pendingIce.push(m.c)
  })
  net.on('pong', (m: { to: string; t: number }) => { if (m.to === id) gotPong(m.t) })
  net.on('to', (m: { to: string; ev: PadEvent }) => { if (m.to === id) eventCb(m.ev) })

  const hello = () => { if (mode !== 'rtc') net.send('rtc-hello', { id }) }
  hello()
  const helloTimer = setInterval(hello, HELLO_MS)

  const direct = () => events?.readyState === 'open' && input?.readyState === 'open'
  const sendInput = () => {
    const msg = { k: 'i', s: ++seq, vx, vy }
    if (mode === 'rtc') sendDc(input, msg)
    else if (mode === 'relay') net.send('in', { id, ...msg })
    sentVx = vx; sentVy = vy; lastSend = Date.now()
  }
  const tick = setInterval(() => {
    const next: LinkMode = direct() ? 'rtc' : Date.now() - since > RELAY_AFTER_MS ? 'relay' : 'none'
    if (next !== mode) { mode = next; modeCb(mode); if (mode === 'none') since = Date.now() }
    if (mode === 'none') return
    const gap = Date.now() - lastSend
    const changed = vx !== sentVx || vy !== sentVy
    if ((changed && gap >= (mode === 'rtc' ? INPUT_MS : INPUT_RELAY_MS)) || gap >= KEEPALIVE_MS) sendInput()
  }, INPUT_MS)
  const pingTimer = setInterval(() => {
    const msg = { k: 'p', t: performance.now(), r: rtt }
    if (mode === 'rtc') sendDc(events, msg)
    else if (mode === 'relay') net.send('in', { id, ...msg })
  }, 1000)

  return {
    setInput: (x, y) => { vx = Math.round(x * 100) / 100; vy = Math.round(y * 100) / 100 },
    sendEvent: ev => {
      const msg = { k: 'e', ev }
      if (!sendDc(events, msg)) net.send('in', { id, ...msg })
    },
    onEvent: cb => { eventCb = cb },
    onMode: cb => { modeCb = cb; cb(mode) },
    onRtt: cb => { rttCb = cb },
    close: () => {
      clearInterval(helloTimer); clearInterval(tick); clearInterval(pingTimer)
      pc?.close(); net.close()
    },
  }
}
