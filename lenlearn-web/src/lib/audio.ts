'use client'
// Central audio manager: stopAll() is called on every question change so nothing overlaps or leaks.
let el: HTMLAudioElement | null = null
let extra: HTMLAudioElement[] = []
let ctx: AudioContext | null = null
let clipTimer: ReturnType<typeof setTimeout> | null = null
let metaHandler: (() => void) | null = null

// Player volume 0..1 for every song, clip and spoken line; kept on this device.
let vol: number | null = null
export function getVolume() {
  if (vol == null) { try { const v = Number(localStorage.getItem('ll.vol')); vol = Number.isFinite(v) && localStorage.getItem('ll.vol') != null ? Math.min(1, Math.max(0, v)) : 1 } catch { vol = 1 } }
  return vol
}
export function setVolume(v: number) {
  vol = Math.round(Math.min(1, Math.max(0, v)) * 20) / 20
  try { localStorage.setItem('ll.vol', String(vol)) } catch {}
  if (el) el.volume = vol
  for (const a of extra) a.volume = MIX_GAIN * vol
  if (wgain) wgain.gain.value = vol
  try { window.dispatchEvent(new Event('ll-vol')) } catch {}
}
const MIX_GAIN = 0.85

export function stopAll() {
  try {
    if (clipTimer) { clearTimeout(clipTimer); clipTimer = null }
    if (el && metaHandler) { el.removeEventListener('loadedmetadata', metaHandler); metaHandler = null }
    if (el) {
      el.pause()
      el.onerror = null
      el.onended = null
      el.removeAttribute('src')
      el.load()
    }
    for (const a of extra) { a.pause(); a.removeAttribute('src'); a.load() }
    stopWeb()
    extra = []
    if (typeof speechSynthesis !== 'undefined') speechSynthesis.cancel()
  } catch {}
}

export function hasVoice(lang: string) {
  if (typeof speechSynthesis === 'undefined') return false
  const p = lang.slice(0, 2).toLowerCase()
  return speechSynthesis.getVoices().some(v => v.lang.toLowerCase().startsWith(p))
}

export function waitVoices(ms = 1500): Promise<void> {
  return new Promise(res => {
    if (typeof speechSynthesis === 'undefined') return res()
    if (speechSynthesis.getVoices().length) return res()
    const done = () => { speechSynthesis.removeEventListener('voiceschanged', done); res() }
    speechSynthesis.addEventListener('voiceschanged', done)
    setTimeout(done, ms)
  })
}

export function speak(text: string, lang: string, rate = 0.9, pitch = 1) {
  if (typeof speechSynthesis === 'undefined') return false
  speechSynthesis.cancel()
  const u = new SpeechSynthesisUtterance(text)
  u.lang = lang
  u.rate = rate
  u.pitch = pitch
  u.volume = getVolume()
  const voices = speechSynthesis.getVoices()
  const v = voices.find(x => x.lang.toLowerCase() === lang.toLowerCase()) ?? voices.find(x => x.lang.toLowerCase().startsWith(lang.slice(0, 2).toLowerCase()))
  if (v) u.voice = v
  speechSynthesis.speak(u)
  return true
}

export function playClip(src: string, rate = 1, fallback?: () => void, maxMs?: number, startSec = 0) {
  stopAll()
  if (!el) {
    el = new Audio()
    el.preload = 'auto'
  }
  el.src = src
  el.volume = getVolume()
  el.defaultPlaybackRate = rate
  el.playbackRate = rate
  ;(el as any).preservesPitch = false
  el.onerror = () => fallback?.()
  const e = el
  if (startSec > 0) {
    metaHandler = () => { try { e.currentTime = startSec } catch {} }
    e.addEventListener('loadedmetadata', metaHandler, { once: true })
  }
  if (maxMs) clipTimer = setTimeout(() => e.pause(), maxMs)
  return e.play().catch(() => fallback?.())
}

// Plays several clips at once (mashup). Cross-origin audio cannot be routed through WebAudio, so plain elements are used.
export function playMix(srcs: string[], volume = MIX_GAIN, startSec = 0, durSec = 0) {
  stopAll()
  extra = srcs.map(s => {
    const a = new Audio()
    a.src = s
    a.volume = volume * getVolume()
    return a
  })
  extra.forEach(a => {
    if (startSec > 0) a.addEventListener('loadedmetadata', () => { try { a.currentTime = startSec } catch {} }, { once: true })
    a.play().catch(() => {})
  })
  if (durSec) clipTimer = setTimeout(() => extra.forEach(a => a.pause()), durSec * 1000)
}

export type TapStyle = 'click' | 'bubble' | 'wood' | 'glass' | 'off'
export type SfxKind = 'ok' | 'bad' | 'pass' | 'tick' | 'go' | 'warn' | 'done' | 'tap'

export function unlockSfx() {
  try {
    const AC = window.AudioContext || (window as any).webkitAudioContext
    if (!AC) return
    ctx = ctx ?? new AC()
    if (ctx.state === 'suspended') void ctx.resume()
  } catch {}
}

function tone(c: AudioContext, freq: number, start: number, dur: number, gain: number, type: OscillatorType = 'triangle', freqEnd?: number, filterHz?: number) {
  const o = c.createOscillator()
  const g = c.createGain()
  o.type = type
  o.frequency.setValueAtTime(freq, start)
  if (freqEnd != null) o.frequency.exponentialRampToValueAtTime(Math.max(40, freqEnd), start + dur)
  g.gain.setValueAtTime(0.0001, start)
  g.gain.linearRampToValueAtTime(Math.max(0.0001, gain), start + Math.min(0.006, dur * 0.2))
  g.gain.exponentialRampToValueAtTime(0.0001, start + dur)
  if (filterHz) {
    const f = c.createBiquadFilter()
    f.type = 'lowpass'
    f.frequency.setValueAtTime(filterHz, start)
    o.connect(f).connect(g).connect(c.destination)
  } else {
    o.connect(g).connect(c.destination)
  }
  o.start(start)
  o.stop(start + dur + 0.02)
}

export function playTap(style: TapStyle = 'click') {
  if (style === 'off') return
  try {
    const AC = window.AudioContext || (window as any).webkitAudioContext
    if (!AC) return
    ctx = ctx ?? new AC()
    if (ctx.state === 'suspended') void ctx.resume()
    const v = Math.max(0.15, getVolume())
    const t = ctx.currentTime
    if (style === 'click') {
      // Crisp, clean pop (light UI droplet, non-piercing)
      tone(ctx, 680, t, 0.032, 0.11 * v, 'sine', 420, 1800)
    } else if (style === 'bubble') {
      // Upward playful soft bubble
      tone(ctx, 350, t, 0.044, 0.12 * v, 'sine', 600, 1800)
    } else if (style === 'wood') {
      // Warm acoustic wood / marimba tap
      tone(ctx, 480, t, 0.038, 0.12 * v, 'triangle', 310, 1400)
      tone(ctx, 240, t, 0.028, 0.06 * v, 'sine', 160, 900)
    } else if (style === 'glass') {
      // Delicate soft glass pluck
      tone(ctx, 880, t, 0.045, 0.075 * v, 'sine', 840, 2200)
      tone(ctx, 1320, t, 0.03, 0.025 * v, 'sine', undefined, 2400)
    }
  } catch {}
}

export function sfx(kind: SfxKind) {
  if (kind === 'tap') { playTap('click'); return }
  try {
    const AC = window.AudioContext || (window as any).webkitAudioContext
    if (!AC) return
    ctx = ctx ?? new AC()
    if (ctx.state === 'suspended') void ctx.resume()
    const v = Math.max(0.15, getVolume())
    const t = ctx.currentTime
    if (kind === 'ok') {
      // Bright rising chime (ding-ding!)
      tone(ctx, 659.25, t, 0.14, 0.24 * v, 'triangle', undefined, 2400)
      tone(ctx, 880, t + 0.07, 0.24, 0.26 * v, 'triangle', undefined, 2600)
      tone(ctx, 1318.5, t + 0.07, 0.22, 0.10 * v, 'sine')
    } else if (kind === 'pass' || kind === 'bad') {
      // Soft descending buzz/boop
      tone(ctx, 290, t, 0.14, 0.22 * v, 'triangle', 200, 1200)
      tone(ctx, 195, t + 0.10, 0.22, 0.20 * v, 'triangle', 135, 900)
    } else if (kind === 'tick') {
      tone(ctx, 520, t, 0.075, 0.18 * v, 'sine', 420, 1400)
    } else if (kind === 'go') {
      tone(ctx, 660, t, 0.12, 0.22 * v, 'triangle', undefined, 2200)
      tone(ctx, 988, t + 0.08, 0.28, 0.26 * v, 'triangle', undefined, 2400)
    } else if (kind === 'warn') {
      tone(ctx, 640, t, 0.085, 0.20 * v, 'triangle', 560, 1600)
    } else if (kind === 'done') {
      // Round-over chime (3-note warm fanfare)
      tone(ctx, 440, t, 0.15, 0.22 * v, 'triangle', undefined, 2000)
      tone(ctx, 554.37, t + 0.12, 0.15, 0.22 * v, 'triangle', undefined, 2200)
      tone(ctx, 659.25, t + 0.24, 0.38, 0.26 * v, 'triangle', undefined, 2400)
      tone(ctx, 880, t + 0.24, 0.38, 0.12 * v, 'sine')
    }
  } catch {}
}

// ---------- WebAudio helpers (same-origin files only: reverse playback and left/right panning) ----------
let wctx: AudioContext | null = null
let wsrc: AudioBufferSourceNode[] = []
let wgain: GainNode | null = null
const bufCache = new Map<string, Promise<AudioBuffer>>()

function audioCtx() {
  const AC = window.AudioContext || (window as any).webkitAudioContext
  wctx = wctx ?? new AC()
  if (wctx.state === 'suspended') wctx.resume()
  return wctx as AudioContext
}
function out(c: AudioContext) {
  if (!wgain) { wgain = c.createGain(); wgain.connect(c.destination) }
  wgain.gain.value = getVolume()
  return wgain
}
function loadBuffer(src: string) {
  if (!bufCache.has(src)) {
    bufCache.set(src, fetch(src).then(r => r.arrayBuffer()).then(b => audioCtx().decodeAudioData(b)))
  }
  return bufCache.get(src) as Promise<AudioBuffer>
}
export function stopWeb() {
  for (const s of wsrc) { try { s.stop() } catch {} }
  wsrc = []
}
export async function playBuffer(src: string, o: { rate?: number; reverse?: boolean; start?: number; dur?: number }) {
  stopAll()
  stopWeb()
  const c = audioCtx()
  const buf = await loadBuffer(src)
  const start = Math.min(o.start ?? 0, Math.max(0, buf.duration - 0.5))
  const dur = Math.min(o.dur ?? buf.duration, buf.duration - start)
  const sr = buf.sampleRate
  const from = Math.floor(start * sr), len = Math.max(1, Math.floor(dur * sr))
  const slice = c.createBuffer(buf.numberOfChannels, len, sr)
  for (let ch = 0; ch < buf.numberOfChannels; ch++) {
    const data = buf.getChannelData(ch).subarray(from, from + len)
    const out = slice.getChannelData(ch)
    if (o.reverse) for (let i = 0; i < len; i++) out[i] = data[len - 1 - i] ?? 0
    else out.set(data)
  }
  const s = c.createBufferSource()
  s.buffer = slice
  s.playbackRate.value = o.rate ?? 1
  s.connect(out(c))
  s.start()
  wsrc = [s]
}
// Two songs at once; with pan on, song 1 plays only in the left speaker and song 2 only in the right.
export async function playMixPan(srcs: [string, string], o: { pan: boolean; start?: number; dur?: number }) {
  stopAll()
  stopWeb()
  const c = audioCtx()
  const bufs = await Promise.all(srcs.map(loadBuffer))
  wsrc = bufs.map((b, i) => {
    const s = c.createBufferSource()
    s.buffer = b
    const p = c.createStereoPanner()
    p.pan.value = o.pan ? (i === 0 ? -1 : 1) : 0
    const g = c.createGain()
    g.gain.value = 0.85
    s.connect(g).connect(p).connect(out(c))
    const off = Math.min(o.start ?? 0, Math.max(0, b.duration - 0.5))
    s.start(0, off, o.dur || undefined)
    return s
  })
}
