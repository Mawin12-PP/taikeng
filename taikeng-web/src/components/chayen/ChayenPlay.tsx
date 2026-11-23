'use client'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { KIND_TH, loadCards, markSeen, roundCards, type Deck, type LevelPick } from '@/lib/chayen'
import { sfx, unlockSfx } from '@/lib/audio'
import { useSettings } from '@/lib/store'

type Phase = 'intro' | 'count' | 'play' | 'done'
type Mark = { w: string; ok: boolean }

// Tilt: how much the screen faces up. From the orientation angles, the screen's outward axis points up by cos(beta)·cos(gamma):
// +1 lying face up, 0 held upright against the forehead, -1 face down. Same maths on iOS and Android, whatever way the phone is turned.
const facing = (b: number, g: number) => Math.cos((b * Math.PI) / 180) * Math.cos((g * Math.PI) / 180)
const DOWN = -0.6 // face down: correct
const UP = 0.6 // face up: pass
const NEUTRAL = 0.35 // back near upright before the next tilt counts
const FLASH_MS = 650

async function askSensor(): Promise<boolean> {
  const D = (typeof window !== 'undefined' ? (window as any).DeviceOrientationEvent : undefined) as any
  if (!D) return false
  try { if (typeof D.requestPermission === 'function' && (await D.requestPermission()) !== 'granted') return false } catch { return false }
  // desktops expose the event but never send angles: wait briefly for a real reading
  return new Promise(res => {
    const t = setTimeout(() => { window.removeEventListener('deviceorientation', h); res(false) }, 900)
    const h = (e: DeviceOrientationEvent) => {
      if (e.beta == null || e.gamma == null) return
      clearTimeout(t); window.removeEventListener('deviceorientation', h); res(true)
    }
    window.addEventListener('deviceorientation', h)
  })
}

async function goBig() {
  try { await document.documentElement.requestFullscreen?.() } catch {}
  try { await (screen.orientation as any)?.lock?.('landscape') } catch {}
}
function leaveBig() {
  try { (screen.orientation as any)?.unlock?.() } catch {}
  try { if (document.fullscreenElement) document.exitFullscreen?.() } catch {}
}

export function ChayenPlay({ deck, time, pick, onExit }: { deck: Deck; time: number; pick: LevelPick; onExit: () => void }) {
  const [settings] = useSettings()
  const [phase, setPhase] = useState<Phase>('intro')
  const [sensor, setSensor] = useState<boolean | null>(null)
  const [words, setWords] = useState<string[]>([])
  const [i, setI] = useState(0)
  const [marks, setMarks] = useState<Mark[]>([])
  const [flash, setFlash] = useState<'ok' | 'pass' | null>(null)
  const [count, setCount] = useState(3)
  const [left, setLeft] = useState(time)
  const [leftMs, setLeftMs] = useState(time * 1000)
  const lock = useRef(false) // set during the flash between cards
  const flashTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const armed = useRef(true)
  const shownAt = useRef(0)
  const wake = useRef<any>(null)
  const root = useRef<HTMLDivElement>(null)
  // take focus from the deck card behind, or Enter would press that card instead of reaching the game
  useEffect(() => { root.current?.focus({ preventScroll: true }) }, [])
  useEffect(() => { if (root.current) root.current.scrollTop = 0 }, [phase])

  const deal = useCallback(async () => {
    const all = await loadCards()
    setWords(roundCards(all, deck.id, pick))
    setI(0); setMarks([]); setLeft(time); setLeftMs(time * 1000)
  }, [deck.id, pick, time])
  useEffect(() => { deal() }, [deal])

  const begin = async () => {
    unlockSfx()
    const s = askSensor() // iOS asks for permission here, so it must start straight from the tap
    // fullscreen and keep-awake are extras: some browsers leave these requests pending, so the game never waits on them
    void goBig()
    Promise.resolve((navigator as any).wakeLock?.request('screen')).then(w => { wake.current = w }, () => {})
    setSensor(await s)
    setCount(3); setPhase('count')
  }
  // leave fullscreen and let the screen sleep again when the game closes
  useEffect(() => () => { leaveBig(); try { wake.current?.release() } catch {} }, [])

  // 3-2-1 countdown
  useEffect(() => {
    if (phase !== 'count') return
    if (count <= 0) {
      if (settings.sound) sfx('go')
      setPhase('play'); shownAt.current = Date.now(); armed.current = false; return
    }
    if (settings.sound) sfx('tick')
    const id = setTimeout(() => setCount(c => c - 1), 800)
    return () => clearTimeout(id)
  }, [phase, count, settings.sound])

  // round timer
  useEffect(() => {
    if (phase !== 'play') return
    const totalMs = time * 1000
    const end = Date.now() + totalMs
    let last = time
    setLeft(time)
    setLeftMs(totalMs)
    const id = setInterval(() => {
      const remMs = Math.max(0, end - Date.now())
      setLeftMs(remMs)
      const r = Math.max(0, Math.ceil(remMs / 1000))
      if (r !== last) { last = r; setLeft(r); if (r > 0 && r <= 5 && settings.sound) sfx('warn') }
      if (remMs <= 0) { clearInterval(id); if (settings.sound) sfx('done'); setPhase('done') }
    }, 80)
    return () => clearInterval(id)
  }, [phase, time, settings.sound])

  const answer = useCallback((ok: boolean) => {
    if (phase !== 'play' || lock.current || !words[i]) return
    lock.current = true
    setMarks(m => [...m, { w: words[i], ok }])
    setFlash(ok ? 'ok' : 'pass')
    if (settings.sound) sfx(ok ? 'ok' : 'pass')
    if (settings.haptics) navigator.vibrate?.(ok ? 60 : [30, 40, 30])
    if (flashTimer.current) clearTimeout(flashTimer.current)
    flashTimer.current = setTimeout(() => {
      flashTimer.current = null
      setFlash(null)
      lock.current = false
      shownAt.current = Date.now()
      if (i + 1 >= words.length) { if (settings.sound) sfx('done'); setPhase('done') }
      else setI(i + 1)
    }, FLASH_MS)
  }, [phase, words, i, settings.sound, settings.haptics])
  const answerRef = useRef(answer)
  answerRef.current = answer

  // tilt
  useEffect(() => {
    if (phase !== 'play' || !sensor) return
    const h = (e: DeviceOrientationEvent) => {
      if (e.beta == null || e.gamma == null) return
      const f = facing(e.beta, e.gamma)
      if (Math.abs(f) < NEUTRAL) { armed.current = true; return }
      if (!armed.current || lock.current || Date.now() - shownAt.current < 400) return
      if (f <= DOWN) { armed.current = false; answerRef.current(true) }
      else if (f >= UP) { armed.current = false; answerRef.current(false) }
    }
    window.addEventListener('deviceorientation', h)
    return () => window.removeEventListener('deviceorientation', h)
  }, [phase, sensor])

  // results are remembered so the next rounds start with new words
  useEffect(() => { if (phase === 'done') markSeen(deck.id, marks.map(m => m.w)) }, [phase]) // eslint-disable-line react-hooks/exhaustive-deps

  const again = useCallback(async () => { unlockSfx(); await deal(); setCount(3); setPhase('count') }, [deal])
  const againRef = useRef(again)
  againRef.current = again
  const exit = useCallback(() => {
    if (flashTimer.current) { clearTimeout(flashTimer.current); flashTimer.current = null }
    try { wake.current?.release() } catch {}
    leaveBig()
    onExit()
  }, [onExit])
  const beginRef = useRef(begin)
  beginRef.current = begin

  // keyboard: ↓ / Space / Enter correct, ↑ or N pass, Esc leaves the game (same as the X button)
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (e.repeat) return
      if (phase === 'play') {
        if (e.key === 'ArrowDown' || e.key === ' ' || e.key === 'Enter') { e.preventDefault(); answerRef.current(true) }
        else if (e.key === 'ArrowUp' || e.code === 'KeyN') { e.preventDefault(); answerRef.current(false) }
        else if (e.key === 'Escape') { e.preventDefault(); exit() }
      } else if (phase === 'done') {
        if (e.key === 'Enter') { e.preventDefault(); againRef.current() }
        else if (e.key === 'Escape') { e.preventDefault(); exit() }
      } else if (phase === 'count') {
        if (e.key === 'Escape') { e.preventDefault(); exit() }
      } else if (phase === 'intro') {
        if (e.key === 'Enter') { e.preventDefault(); beginRef.current() }
        else if (e.key === 'Escape') { e.preventDefault(); exit() }
      }
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [phase, exit])

  const word = words[i] ?? ''
  const okCount = marks.filter(m => m.ok).length
  const size = word.length > 22 ? 'xl' : word.length > 12 ? 'l' : ''

  return (
    <div ref={root} tabIndex={-1} className={'cy-play' + (phase === 'done' ? ' is-done' : '') + (flash ? ' flash-' + flash : '')} role="dialog" aria-modal="true" aria-label={'ทายคำ ' + deck.title}>
      {phase === 'intro' && (
        <>
          <div className="cy-head">
            <div className="cy-top">
              <button type="button" className="cy-exit" onClick={exit} aria-label="ออกจากเกม"><Icon name="x" size={18} />ออกจากเกม</button>
              <span />
            </div>
          </div>
          <div className="cy-center">
            <p className="cy-deck">{deck.title}</p>
            <p className="cy-help">{KIND_TH[deck.kind]} · {time} วินาที</p>
            <ol className="cy-steps">
              <li>กด &ldquo;เริ่ม&rdquo; แล้วยกเครื่องแนบหน้าผาก หันจอออกให้เพื่อนเห็น</li>
              <li>ทายถูก <b>คว่ำจอลง</b> · ข้าม <b>หงายจอขึ้น</b></li>
              <li>หรือแตะปุ่มบนจอ / คีย์บอร์ด ↓ ถูก ↑ หรือ N ข้าม · Esc ออก</li>
            </ol>
            <div className="cy-row">
              <button className="btn btn-sec btn-lg" onClick={exit}>กลับ<em className="kbd">Esc</em></button>
              <button className="btn btn-pri btn-lg" onClick={begin} disabled={!words.length}><Icon name="play" size={18} />เริ่ม<em className="kbd">Enter</em></button>
            </div>
          </div>
        </>
      )}

      {phase === 'count' && (
        <>
          <div className="cy-head">
            <div className="cy-top">
              <button type="button" className="cy-exit" onClick={exit} aria-label="ออกจากเกม"><Icon name="x" size={18} />ออกจากเกม</button>
              <span />
            </div>
          </div>
          <div className="cy-center"><p className="cy-count" aria-live="assertive">{count || 'เริ่ม!'}</p></div>
        </>
      )}

      {phase === 'play' && (
        <>
          <div className="cy-head">
            <div className="cy-top">
              <button type="button" className="cy-exit" onClick={exit} aria-label="ออกจากเกม" title="ออกจากเกม"><Icon name="x" size={18} />ออกจากเกม</button>
              <span className="cy-score">ถูก {okCount}</span>
              <span className={'cy-time' + (left <= 5 ? ' low' : '')} aria-label={'เหลือเวลา ' + left + ' วินาที'}>{left}s</span>
            </div>
            <div className="cy-bar" role="progressbar" aria-valuemin={0} aria-valuemax={time} aria-valuenow={left} aria-label="เวลานับถอยหลัง">
              <i className={left <= 5 ? 'low' : left <= 15 ? 'warn' : ''} style={{ width: Math.max(0, Math.min(100, (leftMs / (time * 1000)) * 100)) + '%' }} />
            </div>
          </div>
          <div className="cy-center">
            <p className={'cy-word ' + size} aria-live="polite">{flash === 'ok' ? 'ถูก!' : flash === 'pass' ? 'ข้าม' : word}</p>
            {sensor === false && <p className="cy-help">ไม่พบเซ็นเซอร์เอียงเครื่อง ใช้ปุ่มด้านล่างแทน</p>}
          </div>
          <div className="cy-btns">
            <button type="button" className="cy-pass" onClick={() => answer(false)}><Icon name="skip" size={22} />ข้าม<em className="kbd">↑ / N</em></button>
            <button type="button" className="cy-ok" onClick={() => answer(true)}><Icon name="check" size={22} />ถูก<em className="kbd">↓</em></button>
          </div>
        </>
      )}

      {phase === 'done' && (
        <>
          <div className="cy-head">
            <div className="cy-top">
              <button type="button" className="cy-exit" onClick={exit} aria-label="ออกจากเกม"><Icon name="x" size={18} />ออกจากเกม</button>
              <span />
            </div>
          </div>
          <div className="cy-done">
            <p className="cy-deck">{deck.title}</p>
            <p className="cy-big">{okCount}<small> คำ</small></p>
            <p className="cy-help">ทายถูก {okCount} · ข้าม {marks.length - okCount}</p>
            <ul className="cy-list">
              {marks.map((m, k) => <li key={k} className={m.ok ? 'is-ok' : 'is-skip'}><Icon name={m.ok ? 'check' : 'x'} size={16} />{m.w}</li>)}
            </ul>
            <div className="cy-row">
              <button className="btn btn-sec btn-lg" onClick={exit}>เลือกหมวดอื่น<em className="kbd">Esc</em></button>
              <button className="btn btn-pri btn-lg" onClick={again}><Icon name="replay" size={18} />เล่นอีกรอบ<em className="kbd">Enter</em></button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
