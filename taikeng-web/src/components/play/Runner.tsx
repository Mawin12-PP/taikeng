'use client'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { Icon } from '../Icon'
import { Drips } from '../Deco'
import { ChoiceGrid, HangmanPad, LettersInput, OrderInput, SearchInput, SlotTyping } from './inputs'
import { ChainBoard, MetroBoard, PinBoard, RevealStage, Search2Input, VideoStage, WordleGrid } from './boards'
import { gameById } from '@/lib/games'
import type { MatchConfig, Question, WordleRow } from '@/lib/types'
import { norm, shuffle } from '@/lib/util'
import { getVolume, playBuffer, playClip, playMix, playMixPan, setVolume, sfx, speak, stopAll } from '@/lib/audio'
import { setQuestionCtx } from '@/lib/feedback-context'
import { pushRecent, recordMatch, saveBest, useSettings, walletChanged } from '@/lib/store'

type Phase = 'loading' | 'question' | 'reveal' | 'result' | 'error'
type Res = { qi: number; correct: boolean; points: number; player: number; ms: number; answer: string; q: string; reason: 'ok' | 'wrong' | 'skip' | 'time'; note?: string }

const POINTS = [10, 7, 4]
const TOKEN_ERR: Record<string, string> = {
  offline: 'ไม่ได้รับ Token เพราะติดต่อเซิร์ฟเวอร์ไม่ได้',
  'finished too fast': 'เล่นเร็วผิดปกติ จึงไม่ได้รับ Token',
  'match already claimed': 'แมตช์นี้รับ Token ไปแล้ว',
  'match expired': 'แมตช์หมดอายุ จึงไม่ได้รับ Token',
  'too many claims': 'รับ Token ถี่เกินไป ลองใหม่ในอีกสักครู่',
  'score out of range': 'คะแนนไม่ถูกต้อง จึงไม่ได้รับ Token',
  'invalid token': 'ตรวจสอบแมตช์ไม่ผ่าน จึงไม่ได้รับ Token',
}
const REVEAL_MS = 4500

export function useVisualViewport() {
  useEffect(() => {
    // iOS / iPadOS: when the on-screen keyboard opens, the visible area shrinks AND may slide down (offsetTop).
    // Pin the play screen to that visible area and keep the outer document from scrolling underneath it.
    const vv = window.visualViewport
    const docEl = document.documentElement
    const root = docEl.style
    let focusTimer: ReturnType<typeof setTimeout> | null = null

    const isResult = () => !!document.querySelector('.play-wrap .result')
    const resetWindowScroll = () => {
      if (!isResult() && (window.scrollX !== 0 || window.scrollY !== 0)) {
        window.scrollTo(0, 0)
      }
    }
    const keepStageInputVisible = () => {
      const el = document.activeElement as HTMLElement | null
      const stage = el?.closest('.play-stage') as HTMLElement | null
      if (!el || !stage) return
      const sr = stage.getBoundingClientRect()
      const er = el.getBoundingClientRect()
      if (er.bottom > sr.bottom - 8) stage.scrollTop += er.bottom - sr.bottom + 12
      else if (er.top < sr.top + 8) stage.scrollTop -= sr.top - er.top + 12
    }
    const set = () => {
      const vvh = vv ? vv.height : window.innerHeight
      root.setProperty('--vvh', vvh + 'px')
      root.setProperty('--vvt', (vv ? vv.offsetTop : 0) + 'px')
      const kbOpen = (!vv || vv.scale <= 1.05) && window.innerHeight - vvh > 120
      if (kbOpen) docEl.setAttribute('data-kb', '1')
      else docEl.removeAttribute('data-kb')
      resetWindowScroll()
      keepStageInputVisible()
    }
    const onFocusOut = () => {
      if (focusTimer) clearTimeout(focusTimer)
      requestAnimationFrame(set)
      focusTimer = setTimeout(set, 120)
    }

    set()
    vv?.addEventListener('resize', set)
    vv?.addEventListener('scroll', set)
    window.addEventListener('resize', set)
    window.addEventListener('scroll', resetWindowScroll, { passive: true })
    window.addEventListener('focusout', onFocusOut)
    return () => {
      if (focusTimer) clearTimeout(focusTimer)
      vv?.removeEventListener('resize', set)
      vv?.removeEventListener('scroll', set)
      window.removeEventListener('resize', set)
      window.removeEventListener('scroll', resetWindowScroll)
      window.removeEventListener('focusout', onFocusOut)
      root.removeProperty('--vvh')
      root.removeProperty('--vvt')
      docEl.removeAttribute('data-kb')
    }
  }, [])
}

/* ---------- volume ---------- */
function VolumeControl() {
  const [v, setV] = useState(1)
  useEffect(() => {
    const sync = () => setV(getVolume())
    sync()
    window.addEventListener('tk-vol', sync)
    return () => window.removeEventListener('tk-vol', sync)
  }, [])
  const change = (x: number) => { setV(x); setVolume(x) }
  return (
    <label className="vol" title="ระดับเสียง · Alt+↑ / Alt+↓">
      <button type="button" className="vol-ic" onClick={() => change(v > 0 ? 0 : 1)} aria-label={v > 0 ? 'ปิดเสียง' : 'เปิดเสียง'}>
        <Icon name={v === 0 ? 'volume-x' : v < 0.5 ? 'volume1' : 'volume'} size={18} />
      </button>
      <input type="range" min={0} max={100} step={5} value={Math.round(v * 100)} onChange={e => change(Number(e.target.value) / 100)} aria-label="ระดับเสียง" />
    </label>
  )
}

/* ---------- stage ---------- */
function StageView({ q, hint, progress, done, videoTick, onPlay, onVideoReplay, onClip, onSolo }: { q: Question; hint: number; progress: number; done: boolean; videoTick: number; onPlay: () => void; onVideoReplay: () => void; onClip: () => void; onSolo: (i: number) => void }) {
  const s = q.stage
  const [bad, setBad] = useState(false)
  const [videoBad, setVideoBad] = useState(false)
  useEffect(() => { setBad(false); setVideoBad(false) }, [q.id])
  const used = q.hints.slice(0, hint)
  const zoomOut = used.some(h => h.zoomOut)
  // once answered, the picture is shown whole: no zoom, mask or silhouette
  const showImage = s.image && (done || !(s.imageAtHint && hint < s.imageAtHint))
  const zoom = s.zoom && !done ? { ...s.zoom, level: zoomOut ? Math.max(1, s.zoom.level * 0.5) : s.zoom.level } : null
  const hasSound = !!(s.audio || s.tts || s.mix)
  const soloOn = used.some(h => h.solo)
  const videoUnmuted = !!s.video && (done || used.some(h => h.unmute) || s.video.muted === false)
  const videoFilter = s.video && !done
    ? (used.some(h => h.unblur) && s.video.filter ? s.video.filter.replace(/blur\([^)]*\)/g, '').trim() || undefined : s.video.filter)
    : undefined
  const videoMirror = !!s.video && !done && !!s.video.mirror
  return (
    <div className="stage">
      <p className="stage-prompt">{s.prompt}</p>
      {s.video && (
        <>
          <VideoStage
            key={q.id + '-' + s.video.yt}
            video={s.video}
            unmuted={videoUnmuted}
            filter={videoFilter}
            mirror={videoMirror}
            done={done}
            replayTick={videoTick}
            onReadyStatus={setVideoBad}
          />
          {!videoBad && (
            <div className="sound-row">
              {!done && (
                <button type="button" className="sound" onClick={onVideoReplay}>
                  <Icon name="replay" size={20} /><span>ดูอีกครั้ง</span><em className="kbd kbd-on-dark">Alt+S</em>
                </button>
              )}
              {/* always there, even while the clip is muted, so the level is set before the sound comes on */}
              <VolumeControl />
            </div>
          )}
        </>
      )}
      {showImage && !bad && s.reveal && !done && <RevealStage key={s.image as string} src={s.image as string} mode={s.reveal.mode} seed={s.reveal.seed} boost={used.some(h => h.boost)} progress={progress} onBad={() => setBad(true)} />}
      {showImage && !bad && (!s.reveal || done) && (
        <div
          className={'stage-img ' + (s.imageClass ?? 'photo') + (zoom ? ' zoomed' : '')}
        >
          <img
            src={s.image}
            alt=""
            onError={() => setBad(true)}
            referrerPolicy="no-referrer"
            style={{
              ...(zoom ? { transform: 'scale(' + zoom.level + ')', transformOrigin: zoom.x + '% ' + zoom.y + '%' } : {}),
              ...(s.silhouette && !done ? { filter: s.swatches && s.imageAtHint ? 'grayscale(1) blur(5px)' : 'grayscale(1)' } : {}),
            }}
          />
        </div>
      )}
      {showImage && bad && <div className="stage-img-bad"><Icon name="alert" />โหลดรูปไม่ได้ กดข้ามได้เลย</div>}
      {s.swatches && !s.text && (
        <div className="stage-sw" aria-label="ชุดสี">{s.swatches.map(c => <span key={c} style={{ background: c }} />)}</div>
      )}
      {hasSound && (
        <div className="sound-row">
          <button type="button" className="sound" onClick={onPlay}>
            <Icon name="volume" size={22} /><span>{s.mix ? 'ฟังสองเพลงซ้อนกัน' : s.audio?.steps ? 'ฟัง ' + (s.audio.steps[Math.min(hint, s.audio.steps.length - 1)]) + ' วินาที' : 'ฟัง'}</span><em className="kbd kbd-on-dark">Alt+S</em>
          </button>
          <VolumeControl />
        </div>
      )}
      {s.mix && soloOn && (
        <div className="solo-row">
          <button type="button" className="btn btn-sec" onClick={() => onSolo(0)}><Icon name="play" size={14} />เพลงที่ 1<em className="kbd">Alt+1</em></button>
          <button type="button" className="btn btn-sec" onClick={() => onSolo(1)}><Icon name="play" size={14} />เพลงที่ 2<em className="kbd">Alt+2</em></button>
        </div>
      )}
      {s.clip && hint >= 2 && (
        <div className="sound-row">
          <button type="button" className="btn btn-sec" onClick={onClip}><Icon name="volume" size={16} />ฟังเพลง 2 วินาที<em className="kbd">Alt+C</em></button>
          {!hasSound && <VolumeControl />}
        </div>
      )}
      {s.text && <p className={'stage-text' + (s.text.length > 40 ? ' long' : '')}>{s.text}</p>}
      {s.sub && (
        <p className="stage-sub">
          {s.swatches && s.text && <span className="dot" style={{ background: s.swatches[0] }} />}
          {s.sub}
        </p>
      )}
      {s.strip && (
        <div className="strip" style={{ ['--c' as any]: s.strip.color }} aria-label="สถานีบนสาย">
          {s.strip.items.map((it, i) => (
            <div key={i} className={'sn' + (it.cur ? ' cur' : '') + (it.label === null ? ' q' : '')}>
              <i />
              <span>{it.label ?? '?'}</span>
            </div>
          ))}
        </div>
      )}
      {s.note && <p className="stage-note">{s.note}</p>}
    </div>
  )
}

/* ---------- runner ---------- */
export function GameRunner({ config }: { config: MatchConfig }) {
  const router = useRouter()
  useVisualViewport()
  const game = gameById(config.game)!
  const duel = config.mode === 'duel'
  const [settings] = useSettings()

  const [phase, setPhase] = useState<Phase>('loading')
  const [qs, setQs] = useState<Question[]>([])
  const [perPlayer, setPerPlayer] = useState(config.n) // questions each player gets; fewer than asked when the filter runs short
  const [idx, setIdx] = useState(0)
  const [res, setRes] = useState<Res[]>([])
  const [hint, setHint] = useState(0)
  const [off, setOff] = useState<Set<string>>(new Set())
  const [left, setLeft] = useState(0)
  const [wrongs, setWrongs] = useState(0) // wrong tries on this question; every one costs 25% of the points
  const [fbs, setFbs] = useState<string[]>([]) // feedback from earlier wrong tries (kept so distance clues pile up)
  const [rows, setRows] = useState<WordleRow[]>([])
  const [known, setKnown] = useState<number[]>([]) // spell questions: answer positions found so far
  const [tries, setTries] = useState<string[]>([])
  const knownRef = useRef<number[]>([])
  const [remain, setRemain] = useState(game.timer)
  const [confirmExit, setConfirmExit] = useState(false)
  const [videoTick, setVideoTick] = useState(0)
  const t0 = useRef(0)
  const credited = useRef(false)
  const locked = useRef(false) // set once a question is resolved so a double tap cannot score it twice
  const bank = useRef<{ items: any[]; pool: any[]; ctx: any; rnd: () => number } | null>(null)
  const [reward, setReward] = useState<{ tokens: number; bonus: number; pending: boolean; error?: string; capped?: boolean }>({ tokens: 0, bonus: 0, pending: true })
  const matchToken = useRef<string | null>(null)
  const stageRef = useRef<HTMLDivElement | null>(null)

  // load + build
  useEffect(() => {
    let alive = true
    ;(async () => {
      try {
        if (!game.load || !game.build) throw new Error('ยังไม่เปิดเกมนี้')
        const { pool, ctx } = await game.load()
        let items = pool
        for (const f of game.filters ?? []) {
          const sel = config.filters[f.key]
          if (sel && sel.length) items = items.filter(it => sel.some(v => f.test(it, v)))
        }
        const need = config.n * (duel ? 2 : 1)
        const rnd = Math.random // question order is always random
        // too few items for the filter: play fewer questions, never fill with items outside the filter
        let built = game.build(items, ctx, need, rnd, config.filters)
        if (duel && built.length % 2) built = built.slice(0, -1)
        if (!built.length) throw new Error('ไม่มีโจทย์ตรงกับตัวกรองที่เลือก')
        if (!alive) return
        bank.current = { items, pool, ctx, rnd }
        if (!duel) {
          fetch('/api/match/start', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ game: game.id, n: built.length }) })
            .then(r => r.json()).then(j => { matchToken.current = j.token ?? null }).catch(() => { matchToken.current = null })
        }
        setPerPlayer(duel ? built.length / 2 : built.length)
        setQs(built)
        pushRecent(game.id)
        setPhase('question')
      } catch (e: any) {
        if (alive) { setErr(e?.message ?? 'โหลดโจทย์ไม่สำเร็จ'); setPhase('error') }
      }
    })()
    return () => { alive = false; stopAll() }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
  const [err, setErr] = useState('')

  const q = qs[idx]
  const player = duel ? idx % 2 : 0
  const total = qs.length

  // tell the feedback button which question is on screen
  useEffect(() => {
    if (!q || (phase !== 'question' && phase !== 'reveal')) { setQuestionCtx(null); return }
    const s = q.stage
    setQuestionCtx({
      gameId: game.id, gameTitle: game.title, qid: q.id, index: idx + 1, total, phase,
      prompt: s.prompt, text: s.text, sub: s.sub, media: s.image ?? (s.video ? 'https://youtu.be/' + s.video.yt : undefined) ?? s.audio?.src ?? s.mix?.join(' + ') ?? s.clip,
      inputType: q.input.type, answer: q.reveal.answer, hintsUsed: hint,
    })
  }, [q, phase, idx, total, hint, game.id, game.title])
  useEffect(() => () => setQuestionCtx(null), [])

  // per-question timer
  useEffect(() => {
    if (phase !== 'question') return
    const deadline = Date.now() + game.timer * 1000
    const id = setInterval(() => {
      const r = Math.max(0, Math.ceil((deadline - Date.now()) / 1000))
      setRemain(r)
      if (r <= 0) { clearInterval(id); resolveRef.current(false, 'time', '') }
    }, 200)
    return () => clearInterval(id)
  }, [phase, idx, game.timer])

  // sound on question start
  const replayVideo = useCallback(() => setVideoTick(t => t + 1), [])
  const playStage = useCallback(() => {
    const s = qs[idx]?.stage
    if (!s) return
    if (s.video) { replayVideo(); return }
    const easier = qs[idx].hints.slice(0, hint).some(h => h.easier)
    const speakIt = () => s.tts && speak(s.tts.text, s.tts.lang, s.tts.rate, s.tts.pitch)
    const pan = qs[idx].hints.slice(0, hint).some(h => h.pan)
    if (s.mix) {
      if (pan && s.mixLocal) playMixPan(s.mixLocal, { pan: true, start: s.mixWin?.start, dur: s.mixWin?.dur }).catch(() => playMix(s.mix as string[], 0.85, s.mixWin?.start ?? 0, s.mixWin?.dur ?? 0))
      else playMix(s.mix, 0.85, s.mixWin?.start ?? 0, s.mixWin?.dur ?? 0)
    } else if (s.audio?.steps) {
      // step-up: the same start each time, the clip grows with the hint level; a decoded slice keeps a 1 second clip exact
      const a = s.audio, steps = s.audio.steps
      const o = { start: a.start, dur: steps[Math.min(hint, steps.length - 1)] }
      ;(a.local ? playBuffer(a.local, o) : Promise.reject()).catch(() => playBuffer(a.src, o)).catch(() => playClip(a.src, 1, undefined, o.dur * 1000, a.start ?? 0))
    } else if (s.audio?.reverse) {
      // our own copy first; the iTunes preview also allows cross-origin decoding, so it is the fallback; plain playback last
      const a = s.audio
      const o = { reverse: true, rate: easier ? 0.8 : 1, start: a.start, dur: a.dur }
      ;(a.local ? playBuffer(a.local, o) : Promise.reject()).catch(() => playBuffer(a.src, o)).catch(() => playClip(a.src, 1, speakIt, undefined, a.start ?? 0))
    } else if (s.audio) {
      const base = s.audio.rate ?? 1
      playClip(s.audio.src, easier ? 1 + (base - 1) / 2 : base, speakIt, s.audio.dur ? (s.audio.dur / Math.abs(easier ? 1 + (base - 1) / 2 : base)) * 1000 : undefined, s.audio.start ?? 0)
    } else speakIt()
  }, [qs, idx, hint, replayVideo])
  const playStageRef = useRef(playStage)
  useEffect(() => { playStageRef.current = playStage }, [playStage])
  const playClipHint = useCallback(() => { const c = qs[idx]?.stage.clip; if (c) playClip(c, 1, undefined, 2000) }, [qs, idx])
  const playSolo = useCallback((i: number) => { const m = qs[idx]?.stage.mix; if (m) playClip(m[i]) }, [qs, idx])
  useEffect(() => {
    // through a ref: by the time the delay ends the hint level has been reset for the new question
    if (phase === 'question' && !qs[idx]?.stage.video) { const id = setTimeout(() => playStageRef.current(), 250); return () => { clearTimeout(id); } }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase, idx])
  useEffect(() => { if (phase !== 'question') stopAll() }, [phase])
  // step-up music: opening the next step plays the longer clip straight away
  useEffect(() => {
    if (phase === 'question' && hint > 0 && qs[idx]?.stage.audio?.steps) playStage()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [hint])

  const resolve = useCallback((ok: boolean, reason: Res['reason'], given: string, opts?: { points?: number; scale?: number; note?: string }) => {
    if (phase !== 'question' || !q || locked.current) return
    locked.current = true
    stopAll()
    if (!ok && q.spell && reason !== 'skip' && opts?.points == null) {
      // out of tries or time: points for the letters already found in the right place
      const total = Array.from(q.answers[0]).filter(c => c !== ' ').length
      const got = knownRef.current.length
      opts = { ...opts, points: Math.round((POINTS[hint] * got) / total), note: 'ถูกตำแหน่ง ' + got + ' จาก ' + total + ' ตัว' }
    }
    const points = opts?.points ?? (ok ? Math.max(1, Math.round(POINTS[hint] * (opts?.scale ?? 1))) : 0)
    setRes(r => [...r, { qi: idx, note: opts?.note, correct: ok, points, player, ms: Date.now() - t0.current, answer: q.reveal.answer, q: q.stage.text ?? q.stage.prompt, reason: ok ? 'ok' : reason }])
    if (ok) { if (settings.sound) sfx('ok') }
    else { if (settings.sound) sfx('bad'); if (settings.haptics) navigator.vibrate?.(60) }
    setPhase('reveal')
    void given
  }, [phase, q, idx, hint, player, settings])
  const resolveRef = useRef(resolve)
  useEffect(() => { resolveRef.current = resolve }, [resolve])

  const submit = useCallback((value: string) => {
    if (phase !== 'question' || !q) return
    if (q.split) {
      let given: string[] = []
      try { given = JSON.parse(value) } catch {}
      const rest = [...q.answers]
      let n = 0
      for (const g of given) { const i = rest.findIndex(a => norm(a) === norm(g)); if (i >= 0) { rest.splice(i, 1); n++ } }
      return resolve(n === q.answers.length, n ? 'ok' : 'wrong', value, { points: n * 5, note: 'ถูก ' + n + ' จาก ' + q.answers.length + ' เพลง' })
    }
    const ok = q.answers.some(a => norm(a) === norm(value))
    if (ok) return resolve(true, 'ok', value, wrongs ? { scale: Math.max(0.25, 1 - 0.25 * wrongs), note: 'ตอบผิด ' + wrongs + ' ครั้งก่อนหน้า คะแนนลด' } : undefined)
    if (q.spell) {
      const ans = Array.from(q.answers[0].toLowerCase()), g = Array.from(value.toLowerCase())
      const hit = ans.map((c, i) => (c !== ' ' && g[i] === c ? i : -1)).filter(i => i >= 0)
      const k = [...new Set([...knownRef.current, ...hit])].sort((a, b) => a - b)
      knownRef.current = k
      setKnown(k)
      setTries(t => [...t, value])
      if (left > 1) {
        setLeft(l => l - 1)
        setFbs(['ถูกตำแหน่ง ' + hit.length + ' จาก ' + ans.filter(c => c !== ' ').length + ' ตัว · เหลืออีก ' + (left - 1) + ' ครั้ง'])
        if (settings.sound) sfx('bad')
        if (settings.haptics) navigator.vibrate?.(40)
        return
      }
      return resolve(false, 'wrong', value)
    }
    if (q.wordle) {
      const row = q.wordle.grade(value)
      if (row) setRows(r => [...r, row])
      if (left > 1) {
        setLeft(l => l - 1)
        setFbs(['ยังไม่ใช่ ดูช่องสีเพื่อบีบวง'])
        if (settings.sound) sfx('bad')
        if (settings.haptics) navigator.vibrate?.(40)
        return
      }
      return resolve(false, 'wrong', value)
    }
    // every other answer type: keep trying until right, skip, or time runs out; each wrong try costs points
    if (q.input.type === 'hangman') return resolve(false, 'wrong', value)
    setWrongs(w => w + 1)
    setOff(o => new Set([...o, value]))
    const m = q.feedback?.(value)
    setFbs(l => (m ? [...l, m] : ['ยังไม่ถูก ลองใหม่ได้ (ตอบผิดแล้วคะแนนลด) หรือกดข้าม']))
    if (settings.sound) sfx('bad')
    if (settings.haptics) navigator.vibrate?.(40)
  }, [phase, q, left, wrongs, resolve, settings])

  const advanced = useRef(-1) // last idx already advanced from, so a timer and an Enter press cannot skip a question
  const next = useCallback(() => {
    if (advanced.current === idx) return
    advanced.current = idx
    if (idx + 1 >= total) { setPhase('result'); return }
    setIdx(idx + 1)
    setTimeout(() => setPhase('question'), 0) // duel: the next question is the other player's turn straight away
  }, [idx, total])

  // set per-question state whenever a new question is shown
  useEffect(() => {
    if (phase === 'question') {
      locked.current = false
      setHint(0); setOff(new Set()); setFbs([]); setRows([]); setWrongs(0); setKnown([]); setTries([]); knownRef.current = []
      setLeft(qs[idx]?.attempts ?? 1)
      setRemain(game.timer)
      t0.current = Date.now()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase, idx])

  // auto-advance after reveal
  useEffect(() => {
    if (phase !== 'reveal' || duel) return // in a duel the players tap next themselves
    const id = setTimeout(next, REVEAL_MS)
    return () => clearTimeout(id)
  }, [phase, next, duel])

  // Enter goes to the next question while the answer is shown (ignores key repeat and the Enter that just submitted the answer)
  useEffect(() => {
    if (phase !== 'reveal') return
    const shown = Date.now()
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Enter' || e.repeat || Date.now() - shown < 350) return
      e.preventDefault()
      next()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [phase, next])

  // While a question is open: N skips it (Alt+N while typing an answer), and typing anywhere
  // (say after clicking the play button) goes into the answer field
  const lettersTaken = q?.input.type === 'hangman' || q?.input.type === 'letters' // these games read letter keys themselves
  // games with a text field or letter keys: plain N would type, so the label says Alt+N (N still skips when no field has focus)
  const altSkip = lettersTaken || ['search', 'search2', 'typing', 'chain'].includes(q?.input.type ?? '')
  useEffect(() => {
    if (phase !== 'question') return
    const onKey = (e: KeyboardEvent) => {
      if (e.defaultPrevented || e.ctrlKey || e.metaKey || document.querySelector('[role="dialog"]')) return
      const a = document.activeElement as HTMLElement | null
      const typing = !!a && ((a.tagName === 'INPUT' && (a as HTMLInputElement).type !== 'range') || a.tagName === 'TEXTAREA' || a.tagName === 'SELECT' || a.isContentEditable)
      if (e.code === 'KeyN' && !e.repeat && (e.altKey || (!typing && !lettersTaken))) { e.preventDefault(); resolveRef.current(false, 'skip', ''); return }
      if (e.altKey) return
      if (e.key.length !== 1 && e.key !== 'Backspace') return
      if (typing) return
      const field = document.querySelector<HTMLInputElement>('.play-answer input:not([disabled]):not([type="hidden"])')
      field?.focus({ preventScroll: true }) // focusing during keydown lets this same key land in the field
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [phase, lettersTaken])

  const useHint = () => {
    if (!q || phase !== 'question' || hint >= 2) return
    const h = q.hints[hint]
    if (h.eliminate && q.input.type === 'choice') {
      const wrong = q.input.choices.filter(c => !q.answers.some(a => norm(a) === norm(c)) && !off.has(c))
      if (wrong.length > 1) setOff(new Set([...off, shuffle(wrong)[0]]))
    }
    setHint(hint + 1)
  }

  // result bookkeeping
  const scores = useMemo(() => [0, 1].map(p => res.filter(r => r.player === p).reduce((a, r) => a + r.points, 0)), [res])
  const times = useMemo(() => [0, 1].map(p => res.filter(r => r.player === p).reduce((a, r) => a + r.ms, 0)), [res])
  useEffect(() => {
    if (phase !== 'result' || credited.current) return
    credited.current = true
    if (!duel) {
      saveBest(game.id, scores[0])
      recordMatch({ game: game.id, score: scores[0], max: total * 10, correct: res.filter(r => r.correct).length, total, ms: times[0] })
      const tok = matchToken.current
      if (!tok) { setReward({ tokens: 0, bonus: 0, pending: false, error: 'offline' }); return }
      fetch('/api/match/claim', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ token: tok, score: scores[0] }) })
        .then(async r => {
          const j = await r.json()
          if (r.ok) {
            setReward({ tokens: j.tokens, bonus: j.bonus, pending: false, capped: j.capped })
            walletChanged()
          } else setReward({ tokens: 0, bonus: 0, pending: false, error: j.error ?? 'error' })
        })
        .catch(() => setReward({ tokens: 0, bonus: 0, pending: false, error: 'offline' }))
    }
  }, [phase, duel, scores, game.id])

  // Sudden death: one fresh question for each player; repeats while the scores stay level
  const suddenDeath = () => {
    const b = bank.current
    if (!b) return
    const used = new Set(qs.map(x => x.id))
    let more = game.build!(b.items, b.ctx, 6, b.rnd, config.filters).filter(x => !used.has(x.id))
    if (more.length < 2) more = game.build!(b.pool, b.ctx, 6, b.rnd, config.filters).filter(x => !used.has(x.id))
    if (more.length < 2) return
    const n = qs.length
    setQs(q => [...q, more[0], more[1]])
    setIdx(n)
    setPhase('question')
  }
  const leave = () => { stopAll(); router.push('/games/' + game.category) }
  const again = () => { stopAll(); window.location.reload() }

  /* ----- screens ----- */
  // keyboard: refs so the listeners always call the latest handlers
  const soloOn = !!q?.stage.mix && !!q?.hints.slice(0, hint).some(h => h.solo)
  const clipOn = !!q?.stage.clip && hint >= 2
  const keys = useRef({ playStage, playClipHint, playSolo, useHint, leave, again, soloOn, clipOn })
  keys.current = { playStage, playClipHint, playSolo, useHint, leave, again, soloOn, clipOn }
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.repeat) return
      if (confirmExit) {
        if (e.key === 'Escape') { e.preventDefault(); setConfirmExit(false) }
        else if (e.key === 'Enter') { e.preventDefault(); keys.current.leave() }
        return
      }
      if (phase === 'result') {
        if (document.querySelector('[role="dialog"]')) return
        if (e.key === 'Enter') { e.preventDefault(); keys.current.again() }
        else if (e.key === 'Escape') { e.preventDefault(); keys.current.leave() }
        return
      }
      if (e.key === 'Escape') {
        // Esc does what the X button does: ask before leaving the game
        if (document.querySelector('[role="dialog"]')) return
        e.preventDefault(); setConfirmExit(true); return
      }
      if (!e.altKey || e.ctrlKey || e.metaKey) return
      // e.code, not e.key: Alt+letter types other characters on some keyboards
      const act: Record<string, () => void> = {
        KeyQ: () => setConfirmExit(true),
        ArrowUp: () => setVolume(getVolume() + 0.1),
        ArrowDown: () => setVolume(getVolume() - 0.1),
        ...(phase === 'question' ? {
          KeyS: () => keys.current.playStage(),
          KeyH: () => keys.current.useHint(),
          ...(keys.current.clipOn ? { KeyC: () => keys.current.playClipHint() } : {}),
          ...(keys.current.soloOn ? { Digit1: () => keys.current.playSolo(0), Digit2: () => keys.current.playSolo(1) } : {}),
        } : {}),
      }
      const f = act[e.code]
      if (f) { e.preventDefault(); f() }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [phase, confirmExit])

  if (phase === 'loading') return <div className="play-center"><div className="spinner" aria-label="กำลังโหลดโจทย์" /><p className="muted">กำลังเตรียมโจทย์</p></div>
  if (phase === 'error')
    return (
      <div className="play-center">
        <p className="h3">เริ่มเกมไม่ได้</p>
        <p className="muted">{err}</p>
        <Link className="btn btn-pri" href={'/games/' + game.category}>กลับหน้าหมวด</Link>
      </div>
    )

  if (phase === 'result') {
    const max = (duel ? perPlayer : total) * 10
    const w = scores[0] === scores[1] ? (times[0] === times[1] ? -1 : times[0] < times[1] ? 0 : 1) : scores[0] > scores[1] ? 0 : 1
    const rows = qs.map((_, i) => ({ i, r: res.filter(x => x.qi === i).pop() }))
    const answered = rows.filter(x => x.r).length
    return (
      <div className="result">
        <div className="result-top">
          <button className="icon-btn" onClick={leave} aria-label="กลับ"><Icon name="x" /></button>
          <span className="muted">{game.title} · {duel ? 'Duel' : 'Solo'}</span>
          <span style={{ width: 40 }} />
        </div>
        {!duel ? (
          <div className="res-card">
            <Drips color="var(--blue)" shade="var(--blue-edge)" />
            <span className="muted">คะแนนรวม</span>
            <span className="res-score"><span className="res-big">{scores[0]}</span><span className="muted mono">/ {max}</span></span>
            <span className={'token-pill' + (reward.error ? ' err' : '')}><Icon name={reward.error ? 'alert' : 'coins'} size={16} />{reward.pending ? 'กำลังนับ Token' : reward.error ? TOKEN_ERR[reward.error] ?? 'ไม่ได้รับ Token' : '+' + (reward.tokens + reward.bonus) + ' Token' + (reward.bonus ? ' (รวมโบนัสชาเลนจ์ ' + reward.bonus + ')' : '') + (reward.capped ? ' · ถึงเพดานรายวันแล้ว' : '')}</span>
          </div>
        ) : (
          <div className="res-card duel">
            <span className="muted">{w < 0 ? 'เสมอ คะแนนและเวลาเท่ากัน' : 'ผู้เล่น ' + (w + 1) + ' ชนะ'}</span>
            <div className="duel-sc">
              {[0, 1].map(p => (
                <div key={p} className={w === p ? 'win' : ''}>
                  <small>ผู้เล่น {p + 1}</small><b>{scores[p]}</b><small className="mono">{(times[p] / 1000).toFixed(1)} วิ</small>
                </div>
              ))}
            </div>
            {scores[0] === scores[1] && w >= 0 && <span className="muted">คะแนนเท่ากัน ตัดสินด้วยเวลารวมที่น้อยกว่า หรือดวลต่อ</span>}
            {scores[0] === scores[1] && <button className="btn btn-sec" onClick={suddenDeath}><Icon name="swords" size={16} />ดวลต่อทีละข้อ (Sudden Death)</button>}
            <span className="muted small">โหมด Duel ยังไม่แจก Token</span>
          </div>
        )}
        <div className="stat-row">
          <div><b>{res.filter(r => r.correct).length}/{total}</b><small>ตอบถูก</small></div>
          <div><b>{(duel ? times[0] + times[1] : times[0]) / 1000 | 0}</b><small>วินาทีรวม</small></div>
          <div><b>{total - answered + res.filter(r => r.reason === 'skip' || r.reason === 'time').length}</b><small>ข้าม/หมดเวลา</small></div>
        </div>
        <ul className="review">
          {rows.map(({ i, r }) => (
            <li key={i} title={r ? r.answer : 'ไม่ได้ตอบ'}>
              <span className={r?.correct ? 'ok' : 'no'}><Icon name={r?.correct ? 'check' : 'x'} size={12} /></span>
              <span className="rv-a">{i + 1}. {r ? r.answer : 'ไม่ได้ตอบ'}</span>
              {duel && r && <span className="muted small">P{r.player + 1}</span>}
              <span className="mono rv-p">{r ? r.points : 0}</span>
            </li>
          ))}
        </ul>
        <div className="result-actions">
          <button className="btn btn-sec" onClick={leave}>กลับหน้าหมวด<em className="kbd">Esc</em></button>
          <button className="btn btn-pri" onClick={again}>เล่นอีกครั้ง<em className="kbd">Enter</em></button>
        </div>
      </div>
    )
  }

  if (!q) return null
  const usedHints = q.hints.slice(0, hint)
  const swapToChoices = usedHints.find(h => h.toChoices && h.toChoices.length)?.toChoices
  const revealMode = [...usedHints].reverse().find(h => h.reveal)?.reveal
  const answerRaw = q.answers[0]
  const lastRes = res[res.length - 1]
  const hintCost = [3, 6]
  const boardInput = q.input.type === 'chain' || q.input.type === 'pin' || q.input.type === 'metro'
  const baseProg = phase === 'question' ? 1 - remain / game.timer : 1
  const progress = phase === 'question' ? Math.min(1, Math.max(0.04, baseProg * 0.9 + (usedHints.some(h => h.boost) ? 0.35 : 0))) : 1
  const finishBoard = (ok: boolean, opts?: { points?: number; scale?: number; note?: string }) => resolve(ok, ok ? 'ok' : 'wrong', '', opts)

  return (
    <div
      className={'play' + (phase === 'reveal' ? ' is-reveal' : '')}
      onWheel={e => {
        if (e.target === e.currentTarget && stageRef.current) stageRef.current.scrollTop += e.deltaY
      }}
    >
      <header className="play-top">
        <button className="icon-btn" onClick={() => setConfirmExit(true)} aria-label="ออกจากเกม (Esc)" title="ออกจากเกม · Esc"><Icon name="x" /></button>
        <div className="prog" aria-label={'ข้อ ' + (idx + 1) + ' จาก ' + total}>
          {qs.map((_, i) => {
            const r = res[i]
            return <i key={i} className={r ? (r.correct ? 'd' : 'w') : i === idx ? 'c' : ''} />
          })}
        </div>
        <span className="play-score mono">{duel ? scores[0] + ' · ' + scores[1] : scores[0]}</span>
      </header>
      <div className="timer">
        <Icon name="timer" size={14} />
        <div className="timer-bar"><i key={idx} style={phase === 'question' ? { animation: 'timerbar ' + game.timer + 's linear forwards' } : { width: 0, transition: 'none' }} className={remain <= 5 ? 'low' : ''} /></div>
        <span className={'mono' + (remain <= 5 ? ' low' : '')}>{phase === 'question' ? remain : '–'}</span>
      </div>
      {duel && <p className="turn">ตาของผู้เล่น {player + 1} · ข้อ {Math.floor(idx / 2) + 1} / {perPlayer}</p>}

      <div ref={stageRef} className={'play-stage' + (boardInput ? ' has-board' : '')}>
        <StageView q={q} hint={hint} progress={progress} done={phase === 'reveal'} videoTick={videoTick} onPlay={playStage} onVideoReplay={replayVideo} onClip={playClipHint} onSolo={playSolo} />
        {q.input.type === 'chain' && <ChainBoard key={q.id} start={q.input.start} end={q.input.end} mode={q.input.mode} names={q.input.names} hint={hint} onFinish={finishBoard} done={phase !== 'question'} />}
        {q.input.type === 'pin' && <PinBoard key={q.id} lat={q.input.lat} lon={q.input.lon} thai={q.input.thai} hint={hint} onFinish={finishBoard} done={phase !== 'question'} />}
        {q.input.type === 'metro' && <MetroBoard key={q.id} stations={q.input.stations} color={q.input.color} hint={hint} onFinish={finishBoard} done={phase !== 'question'} />}
        {q.wordle && <WordleGrid cols={q.wordle.cols} rows={rows} max={q.attempts ?? 5} />}
        {phase === 'question' && usedHints.map((h, i) => h.text && <p key={i} className="hint-out"><Icon name="bulb" size={14} />{h.text}</p>)}
        {phase === 'question' && q.spell && tries.length > 0 && (
          <div className="tries" aria-label="คำที่ทายไปแล้ว">
            {tries.map((t, ti) => (
              <p key={ti} className="try-row">
                {Array.from(answerRaw).map((c, i) => {
                  const g = Array.from(t)[i] ?? ''
                  return c === ' ' ? <span key={i} className="try-gap" /> : <span key={i} className={'try-c' + (g.toLowerCase() === c.toLowerCase() ? ' ok' : '')}>{g || '·'}</span>
                })}
              </p>
            ))}
          </div>
        )}
        {phase === 'question' && fbs.map((m, i) => <p key={i} className={'fb' + (i < fbs.length - 1 ? ' old' : '')}><Icon name="alert" size={14} />{m}</p>)}
        {phase === 'reveal' && lastRes && (
          <div className={'reveal ' + (lastRes.correct ? 'ok' : 'no')} role="status">
            {lastRes.correct ? <Drips color="var(--accent)" shade="var(--accent-edge)" /> : <Drips color="var(--tomato)" shade="var(--tomato-edge)" />}
            <div className="reveal-h"><Icon name={lastRes.correct ? 'check' : 'x'} size={18} />{lastRes.correct ? 'ถูกต้อง +' + lastRes.points : lastRes.points > 0 ? 'ได้บางส่วน +' + lastRes.points : lastRes.reason === 'time' ? 'หมดเวลา' : lastRes.reason === 'skip' ? 'ข้ามข้อนี้' : 'ยังไม่ถูก'}</div>
            <p className="reveal-a">{q.reveal.answer}</p>
            {q.reveal.image && q.reveal.image !== q.stage.image && <img className="reveal-logo" src={q.reveal.image} alt="" referrerPolicy="no-referrer" onError={e => { e.currentTarget.style.display = 'none' }} />}
            {(lastRes.note || q.reveal.note) && <p className="reveal-n">{[lastRes.note, q.reveal.note].filter(Boolean).join(' · ')}</p>}
            <div className="reveal-bar"><i style={{ animationDuration: REVEAL_MS + 'ms' }} /></div>
            <button className="btn btn-pri" onClick={next}>{idx + 1 >= total ? 'ดูสรุปผล' : 'ข้อถัดไป (Enter)'}<Icon name="arrow-right" size={16} /></button>
          </div>
        )}
      </div>

      {phase === 'question' && (
        <div className="play-answer">
          <div className="hintbar">
            <button className="btn btn-sec" disabled={hint !== 0} onClick={useHint}><Icon name={q.hints[0].listen ? 'volume' : 'bulb'} size={16} />{q.hints[0].listen ? 'ฟัง ' + q.hints[0].listen + ' วิ' : 'ใบ้ 1'} <em>−{hintCost[0]}</em>{hint === 0 && <em className="kbd">Alt+H</em>}</button>
            <button className="btn btn-sec" disabled={hint !== 1} onClick={useHint}><Icon name={q.hints[1].listen ? 'volume' : 'bulb'} size={16} />{q.hints[1].listen ? 'ฟัง ' + q.hints[1].listen + ' วิ' : 'ใบ้ 2'} <em>−{hintCost[1]}</em>{hint === 1 && <em className="kbd">Alt+H</em>}</button>
            <button className="btn btn-sec" onClick={() => resolve(false, 'skip', '')}><Icon name="skip" size={16} />ข้าม <em className="kbd">{altSkip ? 'Alt+N' : 'N'}</em></button>
          </div>
          <p className="kbd-hint kbd">คีย์ลัด: {q.stage.video ? 'Alt+S ดูอีกครั้ง · Alt+↑/↓ ปรับเสียง · ' : q.stage.audio || q.stage.tts || q.stage.mix ? 'Alt+S ฟังซ้ำ · Alt+↑/↓ ปรับเสียง · ' : ''}Alt+H {q.hints[0].listen ? 'ฟังยาวขึ้น' : 'ใบ้'} · {altSkip ? 'Alt+N' : 'N'} ข้าม · Esc ออก{q.input.type === 'search' || q.input.type === 'search2' ? ' · ↑/↓ เลือกคำตอบ' : ''}</p>
          {boardInput ? null : (
          <>
          {swapToChoices ? (
            <ChoiceGrid choices={shuffledOnce(swapToChoices, q.id)} off={off} onPick={submit} />
          ) : q.input.type === 'search' ? (
            <SearchInput key={q.id} options={q.input.options} placeholder={q.input.placeholder} onSubmit={submit} />
          ) : q.input.type === 'typing' ? (
            <SlotTyping key={q.id} answer={answerRaw} reveal={revealMode} known={q.spell ? known : undefined} onSubmit={submit} />
          ) : q.input.type === 'choice' ? (
            <ChoiceGrid choices={q.input.choices} swatch={q.input.swatch} covers={q.input.covers} off={off} onPick={submit} />
          ) : q.input.type === 'hangman' ? (
            <HangmanPad key={q.id} word={q.input.word} onDone={ok => resolve(ok, ok ? 'ok' : 'wrong', '')} />
          ) : q.input.type === 'letters' ? (
            <LettersInput key={q.id + '-' + wrongs} letters={q.input.letters} length={q.input.length} onSubmit={submit} />
          ) : q.input.type === 'search2' ? (
            <Search2Input key={q.id} options={q.input.options} placeholder={q.input.placeholder} onSubmit={submit} />
          ) : q.input.type === 'order' ? (
            <OrderInput key={q.id + '-' + wrongs} blocks={q.input.blocks} onSubmit={submit} />
          ) : null}
          </>
          )}
        </div>
      )}

      {confirmExit && (
        <div className="overlay" role="dialog" aria-modal="true" aria-label="ออกจากเกม">
          <div className="dialog">
            <h2 className="h3">ออกจากเกมนี้</h2>
            <p className="muted">คะแนนของแมตช์นี้จะไม่ถูกนับ</p>
            <div className="dialog-actions">
              <button className="btn btn-sec" onClick={() => setConfirmExit(false)}>เล่นต่อ<em className="kbd">Esc</em></button>
              <button className="btn btn-pri" onClick={leave}>ออก<em className="kbd">Enter</em></button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

const shuffleCache = new Map<string, string[]>()
function shuffledOnce(choices: string[], key: string) {
  const k = key + '|' + choices.join('|')
  if (!shuffleCache.has(k)) shuffleCache.set(k, shuffle(choices))
  return shuffleCache.get(k)!
}
