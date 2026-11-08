export function mulberry(seed: number) {
  let a = seed >>> 0
  return () => {
    a |= 0
    a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
export function shuffle<T>(arr: T[], rnd: () => number = Math.random): T[] {
  const a = arr.slice()
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1))
    const t = a[i]
    a[i] = a[j]
    a[j] = t
  }
  return a
}
export function pick<T>(arr: T[], rnd: () => number = Math.random): T {
  return arr[Math.floor(rnd() * arr.length)]
}
export function norm(s: string) {
  return s
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^\p{L}\p{N}]+/gu, '')
}
export function haversineKm(la1: number, lo1: number, la2: number, lo2: number) {
  const R = 6371
  const d = Math.PI / 180
  const dLa = (la2 - la1) * d
  const dLo = (lo2 - lo1) * d
  const a = Math.sin(dLa / 2) ** 2 + Math.cos(la1 * d) * Math.cos(la2 * d) * Math.sin(dLo / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(a))
}
export function bearingDeg(la1: number, lo1: number, la2: number, lo2: number) {
  const d = Math.PI / 180
  const y = Math.sin((lo2 - lo1) * d) * Math.cos(la2 * d)
  const x = Math.cos(la1 * d) * Math.sin(la2 * d) - Math.sin(la1 * d) * Math.cos(la2 * d) * Math.cos((lo2 - lo1) * d)
  return ((Math.atan2(y, x) / d) + 360) % 360
}
const DIRS = ['ทิศเหนือ', 'ทิศตะวันออกเฉียงเหนือ', 'ทิศตะวันออก', 'ทิศตะวันออกเฉียงใต้', 'ทิศใต้', 'ทิศตะวันตกเฉียงใต้', 'ทิศตะวันตก', 'ทิศตะวันตกเฉียงเหนือ']
export const dirName = (deg: number) => DIRS[Math.round(deg / 45) % 8]

export function hexToHsl(hex: string): [number, number, number] {
  const m = hex.replace('#', '')
  const f = m.length === 3 ? m.split('').map(c => c + c).join('') : m
  const r = parseInt(f.slice(0, 2), 16) / 255
  const g = parseInt(f.slice(2, 4), 16) / 255
  const b = parseInt(f.slice(4, 6), 16) / 255
  const mx = Math.max(r, g, b)
  const mn = Math.min(r, g, b)
  let h = 0
  let s = 0
  const l = (mx + mn) / 2
  if (mx !== mn) {
    const d = mx - mn
    s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn)
    h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4
    h *= 60
  }
  return [h, s * 100, l * 100]
}
export function hslToHex(h: number, s: number, l: number) {
  s /= 100
  l /= 100
  const k = (n: number) => (n + h / 30) % 12
  const a = s * Math.min(l, 1 - l)
  const f = (n: number) => Math.round(255 * (l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)))))
  return '#' + [f(0), f(8), f(4)].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase()
}
export function dateSeed(d = new Date()) {
  return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate()
}
// the calendar day in Thailand (UTC+7), shared with the server so the daily challenge and its bonus agree
export function bangkokDay(d = new Date()): string {
  const t = new Date(d.getTime() + 7 * 3600_000)
  return String(t.getUTCFullYear() * 10000 + (t.getUTCMonth() + 1) * 100 + t.getUTCDate())
}
export const todayKey = () => bangkokDay()
