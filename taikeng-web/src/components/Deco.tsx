// Decoration for the C4 look: background layer, liquid drips, sparkles and solid category tiles.
// Everything here is aria-hidden and ignores the pointer, so it never gets in the way of the page.
import type { CSSProperties } from 'react'
import { Icon } from './Icon'

type Cat = { color: string; shade: string; on: string }

/** Solid icon tile in a category's color, with the thick bottom edge. */
export function tileStyle(c: Cat): CSSProperties {
  return { background: c.color, color: c.on, boxShadow: '0 4px 0 ' + c.shade + ', inset 0 3px 0 rgba(255,255,255,.28)' }
}

/** Short line shown on the filler tile at the end of each category's cards. */
export const CHEER: Record<string, string> = {
  geo: 'รอบโลกในไม่กี่คลิก',
  transit: 'ป้ายหน้า สถานีอะไร?',
  music: 'เปิดเสียงดังๆ แล้วทายเลย',
  logo: 'เห็นแค่นิดเดียวก็รู้',
  word: 'สะกดถูกไหมนะ?',
  skill: 'ฟังให้ดี ตอบให้ไว',
  other: 'แปลกแต่สนุก',
}

const SPARK = 'M12 0C13 7 17 11 24 12C17 13 13 17 12 24C11 17 7 13 0 12C7 11 11 7 12 0Z'

export function Sparkle({ size = 22, color = 'var(--surface)', delay = 0, style }: { size?: number; color?: string; delay?: 0 | 1 | 2; style?: CSSProperties }) {
  return (
    <svg aria-hidden className={'ll-spark ll-tw' + (delay ? ' d' + delay : '')} width={size} height={size} viewBox="0 0 24 24" style={style}>
      <path d={SPARK} style={{ fill: color }} />
    </svg>
  )
}

function Drip({ left, w, h, color, shade, late }: { left: string; w: number; h: number; color: string; shade: string; late?: boolean }) {
  const v = Math.round((h * 40) / w)
  const a = Math.max(14, v - 26), b = Math.max(18, v - 8)
  const d = `M0 0H40C30 0 28 10 28 ${a}V${b}A8 8 0 0 1 12 ${b}V${a}C12 10 10 0 0 0Z`
  return (
    <span className={'ll-drip' + (late ? ' late' : '')} style={{ left, width: w }}>
      <svg viewBox={`0 0 40 ${v}`} width={w} height={h}>
        <path d={d} style={{ fill: shade }} transform="translate(0 7)" />
        <path d={d} style={{ fill: color }} />
        <ellipse cx="17" cy={Math.max(14, v - 14)} rx="2.5" ry="5" fill="#FFFFFF" opacity=".35" />
      </svg>
    </span>
  )
}

/** Syrupy drips hanging from the bottom edge of the nearest positioned parent (which must not clip overflow). */
export function Drips({ color, shade }: { color: string; shade: string }) {
  return (
    <span className="ll-drips" aria-hidden>
      <Drip left="14%" w={32} h={48} color={color} shade={shade} />
      <Drip left="44%" w={24} h={30} color={color} shade={shade} late />
      <Drip left="72%" w={38} h={62} color={color} shade={shade} />
    </span>
  )
}

const BLOBS: [string, string, string][] = [
  ['var(--blob-1)', 'right', '6vh'], ['var(--blob-2)', 'left', '30vh'], ['var(--blob-3)', 'right', '58vh'], ['var(--blob-4)', 'left', '84vh'],
]
// [icon, side, top, rotate, color]
const ICONS: [string, 'left' | 'right', string, number, string][] = [
  ['music', 'left', '16vh', -14, 'var(--c-music)'], ['flag', 'right', '24vh', 12, 'var(--c-geo)'], ['train', 'left', '48vh', 10, 'var(--c-transit)'],
  ['messages', 'right', '62vh', -10, 'var(--c-word)'], ['headphones', 'left', '78vh', 8, 'var(--c-skill)'], ['game', 'right', '86vh', 14, 'var(--c-other)'],
]
const CONF: [string, 'left' | 'right', string, number, number, number][] = [
  ['var(--c-music)', 'left', '10vh', 14, 30, 30], ['var(--c-transit)', 'right', '12vh', 26, 12, -25], ['var(--pink)', 'right', '40vh', 14, 14, 40],
  ['var(--c-geo)', 'left', '36vh', 13, 13, 0], ['var(--mustard)', 'right', '74vh', 12, 28, 15], ['var(--c-word)', 'left', '64vh', 24, 11, 60],
  ['var(--c-skill)', 'left', '92vh', 12, 28, -20], ['var(--c-music)', 'right', '94vh', 13, 13, 0],
]
const LETTERS: [string, 'left' | 'right', string, string][] = [['?', 'right', '44vh', 'var(--letter-1)'], ['A', 'left', '56vh', 'var(--letter-2)'], ['!', 'right', '80vh', 'var(--letter-3)']]

/** Fixed background layer: soft color blobs, faint category doodles and confetti, kept to the side margins. */
export function DecoBackground() {
  return (
    <div className="ll-deco" aria-hidden>
      {BLOBS.map(([c, side, top], i) => <i key={'b' + i} className="ll-blob" style={{ background: c, [side]: '-220px', top } as CSSProperties} />)}
      <i className="ll-gridpatch" style={{ right: '-40px', top: '50vh' }} />
      {ICONS.map(([name, side, top, r, color], i) => (
        <span key={'i' + i} className="ll-doodle ll-bob" style={{ [side]: '2%', top, color, ['--r' as any]: r + 'deg' } as CSSProperties}><Icon name={name} size={56} strokeWidth={1.6} /></span>
      ))}
      {CONF.map(([c, side, top, w, h, r], i) => (
        <i key={'c' + i} className="ll-conf ll-bob" style={{ background: c, [side]: 3 + (i % 3) + '%', top, width: w, height: h, ['--r' as any]: r + 'deg' } as CSSProperties} />
      ))}
      {LETTERS.map(([l, side, top, c], i) => <span key={'l' + i} className="ll-letter ll-bob" style={{ [side]: '2.5%', top, color: c } as CSSProperties}>{l}</span>)}
      <span className="ll-doodle ll-bob" style={{ left: '3%', top: '70vh', color: 'var(--mustard-edge)', ['--r' as any]: '-12deg' } as CSSProperties}><Icon name="star" size={40} fill="var(--mustard)" /></span>
      <span className="ll-doodle ll-bob" style={{ right: '4%', top: '52vh', color: 'var(--tomato-edge)', ['--r' as any]: '10deg' } as CSSProperties}><Icon name="heart" size={32} fill="var(--tomato)" /></span>
    </div>
  )
}
