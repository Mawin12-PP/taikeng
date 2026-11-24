'use client'
// Several simulated phones side by side, for trying the games on one computer.
// Add a phone with one click; removing a phone takes it out of the room, and adding it back gives a fresh phone.
import { useEffect, useRef, useState } from 'react'
import { Icon } from '../Icon'
import { openNet, type Net } from '@/lib/bg/net'

const NAMES = ['แอน', 'บอส', 'ชมพู่', 'ดิว', 'เอิร์ธ', 'ฟ้า', 'กาย', 'หนิง', 'ไอซ์', 'เจ']
type Seat = { seat: number; name: string }

const store = {
  get: (k: string) => { try { return localStorage.getItem(k) } catch { return null } },
  set: (k: string, v: string) => { try { localStorage.setItem(k, v) } catch {} },
  del: (k: string) => { try { localStorage.removeItem(k) } catch {} },
}

function initial(room: string, n: number): Seat[] {
  try {
    const saved = JSON.parse(store.get('tk-bg-test-' + room) ?? 'null')
    if (Array.isArray(saved)) return saved
  } catch {}
  return Array.from({ length: Math.max(0, Math.min(10, n)) }, (_, i) => ({ seat: i + 1, name: NAMES[i] }))
}

export function TestTable({ room, n }: { room: string; n: number }) {
  const [seats, setSeats] = useState<Seat[] | null>(null)
  const net = useRef<Net | null>(null)

  useEffect(() => { setSeats(initial(room, n)) }, [room, n])
  useEffect(() => { if (seats) store.set('tk-bg-test-' + room, JSON.stringify(seats)) }, [seats, room])
  useEffect(() => {
    if (!room) return
    const c = openNet(room, 'test-table')
    net.current = c
    return () => c.close()
  }, [room])

  if (!seats) return null

  const add = () => {
    if (seats.length >= 10) return
    const used = new Set(seats.map(s => s.name))
    const seat = Math.max(0, ...seats.map(s => s.seat)) + 1
    const name = NAMES.find(x => !used.has(x)) ?? 'คน' + seat
    // a brand new seat number = brand new phone id and keys
    store.del('tk-bg-id-' + seat); store.del('tk-bg-name-' + seat)
    setSeats([...seats, { seat, name }])
  }
  const remove = (s: Seat) => {
    const id = store.get('tk-bg-id-' + s.seat)
    if (id) net.current?.send('leave', { id })
    store.del('tk-bg-id-' + s.seat); store.del('tk-bg-name-' + s.seat)
    setSeats(seats.filter(x => x.seat !== s.seat))
  }
  const setCount = (k: number) => {
    let next = seats
    while (next.length > k) { const last = next[next.length - 1]; remove(last); next = next.slice(0, -1) }
    if (next.length < k) {
      const add2: Seat[] = []
      for (let i = next.length; i < k; i++) {
        const all = [...next, ...add2]
        const used = new Set(all.map(s => s.name))
        const seat = Math.max(0, ...all.map(s => s.seat)) + 1
        store.del('tk-bg-id-' + seat); store.del('tk-bg-name-' + seat)
        add2.push({ seat, name: NAMES.find(x => !used.has(x)) ?? 'คน' + seat })
      }
      next = [...next, ...add2]
    }
    setSeats(next)
  }

  return (
    <div className="bg-test">
      <header className="bg-test-h">
        <b>โต๊ะทดสอบ ห้อง <span className="mono">{room}</span></b>
        <span className="bg-row">
          <span className="small">มือถือ</span>
          {Array.from({ length: 10 }, (_, i) => (
            <button key={i} type="button" className="chip bg-test-n" aria-pressed={seats.length === i + 1} onClick={() => setCount(i + 1)}>{i + 1}</button>
          ))}
        </span>
        <button className="btn btn-sec" disabled={seats.length >= 10} onClick={add}><Icon name="plus" size={16} />เพิ่ม 1 เครื่อง</button>
        <span className="small muted">กด × บนหัวมือถือเพื่อเอาออกจากห้อง (ทำได้ตอนอยู่ห้องรอ)</span>
      </header>
      <div className="bg-test-grid">
        {seats.map(s => (
          <div key={s.seat} className="bg-test-seat">
            <div className="bg-test-seat-h">
              <b>{s.name}</b>
              <button className="icon-btn sm" aria-label={'เอา ' + s.name + ' ออก'} onClick={() => remove(s)}><Icon name="x" size={14} /></button>
            </div>
            <iframe title={'มือถือ ' + s.name} src={`/party/join?room=${room}&seat=${s.seat}&name=${encodeURIComponent(s.name)}`} />
          </div>
        ))}
        {seats.length < 10 && (
          <button type="button" className="bg-test-add" onClick={add}><Icon name="plus" size={28} /><span>เพิ่มมือถือ</span></button>
        )}
      </div>
    </div>
  )
}
