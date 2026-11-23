'use client'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import { Icon } from './Icon'
import { CATS } from '@/lib/games'
import { tileStyle } from './Deco'
import type { FilterDef, GameDef, MatchConfig } from '@/lib/types'
import { norm } from '@/lib/util'
import { readSetup, saveSetup } from '@/lib/store'

export function configToQuery(c: MatchConfig) {
  const p = new URLSearchParams()
  p.set('n', String(c.n))
  p.set('mode', c.mode)
  for (const [k, v] of Object.entries(c.filters)) if (v.length) p.set('f.' + k, v.join('~'))
  return p.toString()
}

/* A filter with many values (music artists): type to find one, picked values show as removable chips. */
function SearchFilter({ f, pool, picked, onToggle }: { f: FilterDef; pool: any[] | null; picked: string[]; onToggle: (v: string) => void }) {
  const [q, setQ] = useState('')
  const [cur, setCur] = useState(0)
  const counts = useMemo(() => {
    const m = new Map<string, number>()
    for (const it of pool ?? []) { const v = f.search!.of(it); if (v) m.set(v, (m.get(v) ?? 0) + 1) }
    return m
  }, [pool, f])
  const list = useMemo(() => {
    const n = norm(q)
    if (!n) return []
    return [...counts.keys()]
      .filter(v => !picked.includes(v) && norm(v).includes(n))
      .sort((a, b) => Number(!norm(a).startsWith(n)) - Number(!norm(b).startsWith(n)) || (counts.get(b) ?? 0) - (counts.get(a) ?? 0))
      .slice(0, 6)
  }, [q, counts, picked])
  useEffect(() => setCur(0), [q])
  const add = (v: string) => { onToggle(v); setQ('') }
  return (
    <div className="sfilter">
      {picked.length > 0 && (
        <div className="chips">
          {picked.map(v => (
            <button key={v} type="button" className="chip" aria-pressed onClick={() => onToggle(v)} aria-label={'เอา ' + v + ' ออก'}>
              {v}{counts.has(v) && <em>{counts.get(v)}</em>}<Icon name="x" size={14} />
            </button>
          ))}
        </div>
      )}
      <label className="field sfilter-field">
        <Icon name="search" size={16} />
        <input
          value={q}
          onChange={e => setQ(e.target.value)}
          placeholder={f.search!.placeholder}
          autoComplete="off"
          spellCheck={false}
          onKeyDown={e => {
            if (e.key === 'ArrowDown') { e.preventDefault(); setCur(c => Math.min(c + 1, list.length - 1)) }
            else if (e.key === 'ArrowUp') { e.preventDefault(); setCur(c => Math.max(c - 1, 0)) }
            else if (e.key === 'Enter' && list[cur]) { e.preventDefault(); e.stopPropagation(); add(list[cur]) }
            else if (e.key === 'Escape' && q) { e.stopPropagation(); setQ('') }
          }}
        />
      </label>
      {list.length > 0 && (
        <ul className="dd" role="listbox" aria-label={f.label}>
          {list.map((v, i) => (
            <li key={v} role="option" aria-selected={i === cur}>
              <button type="button" className={'dd-row' + (i === cur ? ' on' : '')} onMouseEnter={() => setCur(i)} onClick={() => add(v)}>
                <span className="dd-main">{v}</span><span className="dd-sub">{counts.get(v)} เพลง</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export function SetupSheet({ game, onClose }: { game: GameDef; onClose: () => void }) {
  const router = useRouter()
  const cat = CATS[game.category]
  const [filters, setFilters] = useState<Record<string, string[]>>({})
  const [n, setN] = useState(10)
  const [mode, setMode] = useState<'solo' | 'duel'>('solo')
  const [pool, setPool] = useState<any[] | null>(null)

  useEffect(() => {
    const s = readSetup(game.id)
    if (s) { setFilters(s.filters ?? {}); setN(s.n ?? 10); setMode(s.mode ?? 'solo') }
    let alive = true
    game.load?.().then(r => { if (alive) setPool(r.pool) }).catch(() => alive && setPool([]))
    return () => { alive = false }
  }, [game])

  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      else if (e.key === 'Enter' && !e.repeat && !startDisabled.current) { e.preventDefault(); startRef.current() } // Enter starts the game
      else if ((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && !(e.target instanceof HTMLInputElement)) {
        // arrows change the number of questions
        e.preventDefault()
        setN(c => { const all = [5, 10, 20], k = all.indexOf(c) + (e.key === 'ArrowRight' ? 1 : -1); return all[Math.min(all.length - 1, Math.max(0, k))] })
      }
      else if (e.altKey && e.code === 'KeyD') { e.preventDefault(); setMode(m => (m === 'solo' ? 'duel' : 'solo')) } // Alt+D: Solo / Duel
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [onClose])

  const filtered = useMemo(() => {
    if (!pool) return null
    let items = pool
    for (const f of game.filters ?? []) {
      const sel = filters[f.key]
      if (sel && sel.length) items = items.filter(it => sel.some(v => f.test(it, v)))
    }
    return items.length
  }, [pool, filters, game])

  const need = (k: number) => k * (mode === 'duel' ? 2 : 1)
  const state = (k: number) => (filtered == null ? 'ok' : filtered >= need(k) ? 'ok' : (pool?.length ?? 0) >= need(k) ? 'fill' : 'no')
  const toggle = (key: string, v: string) =>
    setFilters(f => ({ ...f, [key]: f[key]?.includes(v) ? f[key].filter(x => x !== v) : [...(f[key] ?? []), v] }))

  useEffect(() => {
    if (state(n) === 'no') { const ok = [5, 10, 20].filter(k => state(k) !== 'no'); if (ok.length) setN(ok[ok.length - 1]) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtered, mode])

  const start = () => {
    const cfg: MatchConfig = { game: game.id, filters, n, mode }
    saveSetup(game.id, { filters, n, mode })
    router.push('/play/' + game.id + '?' + configToQuery(cfg))
  }
  const cur = state(n)
  const startRef = useRef(start)
  const startDisabled = useRef(false)
  startRef.current = start
  startDisabled.current = filtered === 0 && (pool?.length ?? 0) === 0

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label={'ตั้งค่า ' + game.title} onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="sheet">
        <span className="grab" />
        <div className="sheet-h">
          <span className="ic-tile" style={tileStyle(cat)}><Icon name={game.icon} size={22} /></span>
          <div className="grow"><h2 className="h3">{game.title}</h2><p className="muted small">{game.tagline}</p></div>
          <button className="icon-btn" onClick={onClose} aria-label="ปิด (Esc)" title="ปิด · Esc"><Icon name="x" /></button>
        </div>
        <p className="how">{game.how}</p>

        {(game.filters ?? []).map(f => f.search ? (
          <div key={f.key}>
            <span className="lbl">{f.label} · เลือกได้หลายคน ไม่เลือกคือสุ่มทั้งหมด</span>
            <SearchFilter f={f} pool={pool} picked={filters[f.key] ?? []} onToggle={v => toggle(f.key, v)} />
          </div>
        ) : (
          <div key={f.key}>
            <span className="lbl">{f.label} · เลือกได้หลายอัน ไม่เลือกคือสุ่มทั้งหมด</span>
            <div className="chips">
              {f.options.map(o => {
                const c = pool ? pool.filter(it => f.test(it, o.value)).length : null
                return (
                  <button key={o.value} type="button" className="chip" aria-pressed={!!filters[f.key]?.includes(o.value)} disabled={c === 0} onClick={() => toggle(f.key, o.value)}>
                    {o.label}{c != null && <em>{c}</em>}
                  </button>
                )
              })}
            </div>
          </div>
        ))}

        <div>
          <span className="lbl">จำนวนข้อ{mode === 'duel' ? ' ต่อคน' : ''}<em className="kbd"> · ปุ่มลูกศร ← →</em></span>
          <div className="seg3">
            {[5, 10, 20].map(k => (
              <button key={k} type="button" aria-pressed={n === k} disabled={state(k) === 'no'} onClick={() => setN(k)}>{k}</button>
            ))}
          </div>
        </div>

        <div>
          <span className="lbl">โหมด<em className="kbd"> · Alt+D สลับ</em></span>
          <div className="mode2">
            <button type="button" aria-pressed={mode === 'solo'} onClick={() => setMode('solo')}><b><Icon name="user" size={16} />Solo</b><small>เล่นคนเดียว</small></button>
            <button type="button" aria-pressed={mode === 'duel'} onClick={() => setMode('duel')}><b><Icon name="swords" size={16} />Duel</b><small>สลับกันบนเครื่องเดียว</small></button>
          </div>
        </div>

        {filtered != null && (
          <p className={'note' + (cur === 'ok' ? '' : ' warn')}>
            <Icon name={cur === 'ok' ? 'check' : 'alert'} size={16} />
            {mode === 'duel' ? 'Duel ' + n + ' ข้อต่อคน ใช้โจทย์ ' + need(n) + ' ข้อ' : 'ใช้โจทย์ ' + n + ' ข้อ'} · ตรงตัวกรอง {filtered} ข้อ
            {cur === 'fill' ? ' · ไม่พอ จะเติมจากโจทย์อื่นให้ครบ' : ''}
          </p>
        )}
        <button className="btn btn-pri btn-lg" onClick={start} disabled={filtered === 0 && (pool?.length ?? 0) === 0}>
          <Icon name="play" size={18} />เริ่มเล่น (Enter)
        </button>
      </div>
    </div>
  )
}
