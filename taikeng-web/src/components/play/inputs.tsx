'use client'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Icon } from '../Icon'
import type { Option } from '@/lib/types'
import { norm } from '@/lib/util'

/* ---------- Smart search ---------- */
function rank(opts: Option[], q: string, max = 5): Option[] {
  const n = norm(q)
  if (!n) return []
  const scored: { o: Option; s: number }[] = []
  for (const o of opts) {
    const names = [o.label, ...(o.aliases ?? []), o.sub ?? ''].map(norm)
    let s = 99
    for (const nm of names) {
      if (!nm) continue
      if (nm === n) s = Math.min(s, 0)
      else if (nm.startsWith(n)) s = Math.min(s, 1)
      else if (nm.includes(n)) s = Math.min(s, 2)
    }
    if (s < 99) scored.push({ o, s })
  }
  scored.sort((a, b) => a.s - b.s || a.o.label.length - b.o.label.length)
  return scored.slice(0, max).map(x => x.o)
}
const byLabel = (a: Option, b: Option) => a.label.localeCompare(b.label, 'th')

export function SearchInput({ options, placeholder, onSubmit, disabled, onTab, onEmptyEnter, focusTrigger }: { options: Option[]; placeholder?: string; onSubmit: (v: string) => void; disabled?: boolean; onTab?: () => void; onEmptyEnter?: () => void; focusTrigger?: unknown }) {
  const [q, setQ] = useState('')
  const [cur, setCur] = useState(0)
  const ref = useRef<HTMLInputElement>(null)
  const [group, setGroup] = useState('')
  // Options that carry a group (music: the artist) get a small filter next to the field. Picking one lists that group's items.
  const groups = useMemo(() => [...new Set(options.map(o => o.group).filter(Boolean) as string[])].sort((a, b) => a.localeCompare(b, 'th')), [options])
  const pool = useMemo(() => (group ? options.filter(o => o.group === group) : options), [options, group])
  const list = useMemo(() => (group && !norm(q) ? pool.slice().sort(byLabel) : rank(pool, q, group ? 50 : 5)), [pool, q, group])
  useEffect(() => setCur(0), [q, group])
  useEffect(() => { ref.current?.focus({ preventScroll: true }) }, [focusTrigger])
  const pick = (o: Option) => { setQ(''); onSubmit(o.value) }
  return (
    <div className="search">
      {list.length > 0 && (
        <ul className={'dd' + (group ? ' dd-scroll' : '')} role="listbox" aria-label="ตัวเลือกคำตอบ">
          {list.map((o, i) => (
            <li key={o.value} role="option" aria-selected={i === cur}>
              <button type="button" className={'dd-row' + (i === cur ? ' on' : '')} onMouseDown={e => e.preventDefault()} onMouseEnter={() => setCur(i)} onClick={() => pick(o)} disabled={disabled}>
                {o.flag && <img src={o.flag} alt="" className="dd-flag" loading="lazy" />}
                <span className="dd-main">{o.label}</span>
                {o.sub && <span className="dd-sub">{o.sub}</span>}
              </button>
            </li>
          ))}
        </ul>
      )}
      <label className="field">
        <Icon name="search" size={18} />
        <input
          ref={ref}
          value={q}
          onChange={e => setQ(e.target.value)}
          placeholder={placeholder ?? 'พิมพ์เพื่อค้นหา'}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          spellCheck={false}
          enterKeyHint="go"
          disabled={disabled}
          onKeyDown={e => {
            if (e.key === 'ArrowDown') { e.preventDefault(); setCur(c => Math.min(c + 1, list.length - 1)) }
            else if (e.key === 'ArrowUp') { e.preventDefault(); setCur(c => Math.max(c - 1, 0)) }
            else if (e.key === 'Enter' && list[cur] && !e.ctrlKey && !e.metaKey) { e.preventDefault(); pick(list[cur]) }
            else if (e.key === 'Enter' && onEmptyEnter && (!q.trim() || e.ctrlKey || e.metaKey)) { e.preventDefault(); onEmptyEnter() }
            else if (e.key === 'Tab' && onTab && !e.shiftKey) { e.preventDefault(); onTab() }
          }}
        />
        {groups.length > 1 && (
          <select
            className={'grp' + (group ? ' on' : '')}
            value={group}
            onChange={e => { setGroup(e.target.value); ref.current?.focus({ preventScroll: true }) }}
            disabled={disabled}
            aria-label="เลือกศิลปิน"
            title="เลือกศิลปินเพื่อดูเพลงทั้งหมดของศิลปินนั้น"
          >
            <option value="">ศิลปิน</option>
            {groups.map(g => <option key={g} value={g}>{g}</option>)}
          </select>
        )}
      </label>
    </div>
  )
}

/* ---------- Strict typing ---------- */
export function patternOf(answer: string, reveal?: 'first' | 'edges') {
  const chars = answer.split('')
  return chars
    .map((c, i) => {
      if (c === ' ') return ' '
      if (reveal === 'first' && i === 0) return c
      if (reveal === 'edges' && (i === 0 || i === chars.length - 1)) return c
      return '_'
    })
    .join(' ')
}

export function TypingInput({ placeholder, onSubmit, disabled }: { placeholder?: string; onSubmit: (v: string) => void; disabled?: boolean }) {
  const [v, setV] = useState('')
  const ref = useRef<HTMLInputElement>(null)
  useEffect(() => { ref.current?.focus({ preventScroll: true }) }, [])
  return (
    <form className="field-row" onSubmit={e => { e.preventDefault(); if (v.trim()) onSubmit(v.trim()) }}>
      <label className="field">
        <input
          ref={ref}
          value={v}
          onChange={e => setV(e.target.value)}
          placeholder={placeholder ?? 'พิมพ์คำตอบ'}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          spellCheck={false}
          enterKeyHint="go"
          disabled={disabled}
        />
      </label>
      <button className="btn btn-pri" type="submit" disabled={disabled || !v.trim()}>ตอบ</button>
    </form>
  )
}

/* ---------- Type straight into the blanks ---------- */
export function SlotTyping({ answer, reveal, known, onSubmit, disabled }: { answer: string; reveal?: 'first' | 'edges'; known?: number[]; onSubmit: (v: string) => void; disabled?: boolean }) {
  const chars = Array.from(answer)
  const fixed = (i: number) => chars[i] === ' ' || (reveal === 'first' && i === 0) || (reveal === 'edges' && (i === 0 || i === chars.length - 1)) || !!known?.includes(i)
  const free = chars.map((_, i) => i).filter(i => !fixed(i))
  const [typed, setTyped] = useState('')
  const ref = useRef<HTMLInputElement>(null)
  const t = Array.from(typed).slice(0, free.length)
  useEffect(() => { ref.current?.focus({ preventScroll: true }) }, [])
  const build = () => { let k = 0; return chars.map((c, i) => (fixed(i) ? c : t[k++] ?? '')).join('') }
  const cursor = free[t.length]
  let k = 0
  return (
    <form className="tslots-wrap" onSubmit={e => { e.preventDefault(); if (t.length && !disabled) { const val = build(); setTyped(''); onSubmit(val) } }}>
      <div className="tslots" onClick={() => ref.current?.focus({ preventScroll: true })} aria-label={'ช่องคำตอบ ' + free.length + ' ช่อง'}>
        {chars.map((c, i) => {
          if (c === ' ') return <span key={i} className="tgap" />
          const isFixed = fixed(i)
          const ch = isFixed ? c : t[k++] ?? ''
          return <span key={i} className={'tslot' + (isFixed ? (known?.includes(i) ? ' fx ok' : ' fx') : ch ? ' on' : '') + (i === cursor ? ' cur' : '')}>{ch}</span>
        })}
        <input
          ref={ref}
          className="tinput"
          value={typed}
          onChange={e => setTyped(Array.from(e.target.value.replace(/\s/g, '')).slice(0, free.length).join(''))}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          spellCheck={false}
          enterKeyHint="go"
          disabled={disabled}
          aria-label="พิมพ์คำตอบ"
        />
      </div>
      <button className="btn btn-pri" type="submit" disabled={disabled || !t.length}>ตอบ</button>
    </form>
  )
}

/* ---------- Choice grid ---------- */
export function ChoiceGrid({ choices, swatch, covers, off, onPick, disabled }: { choices: string[]; swatch?: boolean; covers?: string[]; off: Set<string>; onPick: (v: string) => void; disabled?: boolean }) {
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      const i = Number(e.key) - 1
      if (i >= 0 && i < choices.length && !off.has(choices[i]) && !disabled) onPick(choices[i])
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [choices, off, onPick, disabled])
  return (
    <div className={'choices' + (swatch ? ' choices-sw' : '')} role="group" aria-label="ตัวเลือก">
      {choices.map((c, i) => (
        <button key={c} type="button" className={'choice' + (off.has(c) ? ' off' : '')} disabled={disabled || off.has(c)} onClick={() => onPick(c)}>
          <span className="choice-k">{i + 1}</span>
          {covers?.[i] && <img className="choice-cover" src={covers[i]} alt="" referrerPolicy="no-referrer" onError={e => { e.currentTarget.style.display = 'none' }} />}
          {swatch ? <span className="choice-sw" style={{ background: c }} aria-label={'สี ' + c} /> : <span className="choice-t">{c}</span>}
        </button>
      ))}
    </div>
  )
}

/* ---------- Hangman ---------- */
const ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')
function Gallows({ wrong }: { wrong: number }) {
  return (
    <svg viewBox="0 0 120 120" className="gallows" aria-label={'ผิดแล้ว ' + wrong + ' จาก 6'}>
      <g fill="none" stroke="currentColor" strokeWidth="4" strokeLinecap="round">
        <path d="M14 108h64M30 108V12h50v16" opacity=".35" />
        {wrong > 0 && <circle cx="80" cy="40" r="11" />}
        {wrong > 1 && <path d="M80 51v28" />}
        {wrong > 2 && <path d="M80 58l-14 14" />}
        {wrong > 3 && <path d="M80 58l14 14" />}
        {wrong > 4 && <path d="M80 79l-12 18" />}
        {wrong > 5 && <path d="M80 79l12 18" />}
      </g>
    </svg>
  )
}
export function HangmanPad({ word, onDone, disabled }: { word: string; onDone: (ok: boolean) => void; disabled?: boolean }) {
  const [guessed, setGuessed] = useState<string[]>([])
  const wrong = guessed.filter(g => !word.includes(g)).length
  const won = word.split('').every(c => guessed.includes(c))
  const doneRef = useRef(false)
  const press = (c: string) => {
    if (guessed.includes(c) || doneRef.current || disabled) return
    setGuessed(g => [...g, c])
  }
  useEffect(() => {
    if (doneRef.current) return
    if (won) { doneRef.current = true; onDone(true) }
    else if (wrong >= 6) { doneRef.current = true; onDone(false) }
  }, [won, wrong, onDone])
  useEffect(() => {
    const h = (e: KeyboardEvent) => { if (e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.toUpperCase(); if (ABC.includes(k)) press(k) }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  })
  return (
    <div className="hang">
      <div className="hang-top">
        <Gallows wrong={wrong} />
        <div className="hang-word" aria-label="คำที่ซ่อนอยู่">
          {word.split('').map((c, i) => <span key={i} className="hang-slot">{guessed.includes(c) || wrong >= 6 ? c : ''}</span>)}
        </div>
      </div>
      <div className="pad">
        {ABC.map(c => {
          const used = guessed.includes(c)
          const bad = used && !word.includes(c)
          return <button key={c} type="button" className={'key' + (used ? (bad ? ' bad' : ' good') : '')} disabled={used || disabled} onClick={() => press(c)}>{c}</button>
        })}
      </div>
    </div>
  )
}

/* ---------- Letter tiles (anagram) ---------- */
export function LettersInput({ letters, length, onSubmit, disabled }: { letters: string[]; length: number; onSubmit: (v: string) => void; disabled?: boolean }) {
  const [used, setUsed] = useState<number[]>([])
  const word = used.map(i => letters[i]).join('')
  // keyboard: type a letter to take a matching tile, Backspace puts the last one back, Enter checks
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (disabled || e.ctrlKey || e.metaKey || e.altKey) return
      if (e.key === 'Backspace') { e.preventDefault(); setUsed(u => u.slice(0, -1)); return }
      if (e.key === 'Enter') { if (used.length === length) { e.preventDefault(); onSubmit(word) } return }
      if (e.key.length !== 1) return
      const k = e.key.toLowerCase()
      const i = letters.findIndex((c, j) => c.toLowerCase() === k && !used.includes(j))
      if (i >= 0 && used.length < length) { e.preventDefault(); setUsed(u => [...u, i]) }
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [letters, length, used, word, onSubmit, disabled])
  return (
    <div className="tiles">
      <div className="slots" aria-live="polite">
        {Array.from({ length }).map((_, i) => (
          <button key={i} type="button" className={'slot' + (used[i] !== undefined ? ' on' : '')} disabled={used[i] === undefined || disabled} onClick={() => setUsed(u => u.filter((_, j) => j !== i))}>
            {used[i] !== undefined ? letters[used[i]] : ''}
          </button>
        ))}
      </div>
      <div className="pool">
        {letters.map((c, i) => <button key={i} type="button" className="tile" disabled={used.includes(i) || disabled} onClick={() => setUsed(u => (u.length < length ? [...u, i] : u))}>{c}</button>)}
      </div>
      <div className="tile-actions">
        <button type="button" className="btn btn-sec" onClick={() => setUsed([])} disabled={!used.length || disabled}><Icon name="undo" size={16} />ล้าง</button>
        <button type="button" className="btn btn-pri" onClick={() => onSubmit(word)} disabled={used.length < length || disabled}>ตรวจคำตอบ<em className="kbd">Enter</em></button>
      </div>
      <p className="kbd-hint kbd">พิมพ์ตัวอักษรเพื่อเลือกแผ่น · Backspace ลบตัวท้าย · Enter ตรวจคำตอบ</p>
    </div>
  )
}

/* ---------- Order blocks ---------- */
export function OrderInput({ blocks, onSubmit, disabled }: { blocks: string[]; onSubmit: (v: string) => void; disabled?: boolean }) {
  const [used, setUsed] = useState<number[]>([])
  // keyboard: number keys take a block, Backspace puts the last one back, Enter checks
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (disabled || e.ctrlKey || e.metaKey || e.altKey) return
      if (e.key === 'Backspace') { e.preventDefault(); setUsed(u => u.slice(0, -1)); return }
      if (e.key === 'Enter') { if (used.length === blocks.length) { e.preventDefault(); onSubmit(used.map(i => blocks[i]).join(' ')) } return }
      const i = Number(e.key) - 1
      if (Number.isInteger(i) && i >= 0 && i < blocks.length && !used.includes(i)) { e.preventDefault(); setUsed(u => [...u, i]) }
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [blocks, used, onSubmit, disabled])
  return (
    <div className="order">
      <div className="order-line" aria-live="polite">
        {used.length === 0 && <span className="order-empty">แตะบล็อกคำเพื่อเรียงประโยค</span>}
        {used.map((bi, i) => <button key={i} type="button" className="block on" disabled={disabled} onClick={() => setUsed(u => u.filter((_, j) => j !== i))}>{blocks[bi]}</button>)}
      </div>
      <div className="order-pool">
        {blocks.map((b, i) => <button key={i} type="button" className="block" disabled={used.includes(i) || disabled} onClick={() => setUsed(u => [...u, i])}>{i < 9 && <span className="block-k kbd">{i + 1}</span>}{b}</button>)}
      </div>
      <div className="tile-actions">
        <button type="button" className="btn btn-sec" onClick={() => setUsed([])} disabled={!used.length || disabled}><Icon name="undo" size={16} />ล้าง</button>
        <button type="button" className="btn btn-pri" onClick={() => onSubmit(used.map(i => blocks[i]).join(' '))} disabled={used.length < blocks.length || disabled}>ตรวจคำตอบ<em className="kbd">Enter</em></button>
      </div>
      <p className="kbd-hint kbd">กดตัวเลขบนบล็อกเพื่อเรียง · Backspace ลบบล็อกท้าย · Enter ตรวจคำตอบ</p>
    </div>
  )
}
