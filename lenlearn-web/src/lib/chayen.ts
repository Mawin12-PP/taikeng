// ชาเย็น (word on your forehead): data built by scripts/build-chayen.mjs from ../data/Chayen_*.csv
import { packObj } from './data'
import { shuffle } from './util'

export type Lv = 'e' | 'm' | 'h'
export type Kind = 'word' | 'act' | 'sound'
export type Deck = { id: string; title: string; group: string; groupTitle: string; kind: Kind; count: Record<Lv, number> }
export type Card = [word: string, level: Lv, decks: string[], tags: string[]]
export type LevelPick = 'all' | 'em' | 'e'

export const LEVEL_PICKS: { v: LevelPick; label: string }[] = [
  { v: 'all', label: 'ทุกระดับ' },
  { v: 'em', label: 'ง่าย + กลาง' },
  { v: 'e', label: 'ง่าย' },
]
export const KIND_ICON: Record<Kind, string> = { word: 'messages', act: 'hand', sound: 'volume' }
export const KIND_TH: Record<Kind, string> = { word: 'ใบ้ด้วยคำพูด', act: 'ห้ามพูด ใช้ท่าทาง', sound: 'ใบ้ด้วยการเลียนเสียง' }

export const loadDecks = () => packObj<{ sample: boolean; decks: Deck[] }>('chayen-decks')
export const loadCards = () => packObj<Card[]>('chayen-cards')

export const countFor = (d: Deck, pick: LevelPick) => d.count.e + (pick !== 'e' ? d.count.m : 0) + (pick === 'all' ? d.count.h : 0)

// Words already shown for a deck are kept on this device, so the next rounds start with fresh cards
const seenKey = (deck: string) => 'll.chayen.seen.' + deck
function readSeen(deck: string): string[] {
  try { return JSON.parse(localStorage.getItem(seenKey(deck)) ?? '[]') } catch { return [] }
}
export function markSeen(deck: string, words: string[]) {
  try { localStorage.setItem(seenKey(deck), JSON.stringify([...new Set([...readSeen(deck), ...words])])) } catch {}
}

/** a shuffled round for a deck: cards not seen yet come first; once fewer than 20 are left the history starts over */
export function roundCards(all: Card[], deck: string, pick: LevelPick): string[] {
  const ok = (l: Lv) => pick === 'all' || l === 'e' || (pick === 'em' && l === 'm')
  const words = all.filter(c => c[2].includes(deck) && ok(c[1])).map(c => c[0])
  let seen = new Set(readSeen(deck))
  if (words.filter(w => !seen.has(w)).length < 20) {
    try { localStorage.removeItem(seenKey(deck)) } catch {}
    seen = new Set()
  }
  const rnd = Math.random
  return [...shuffle(words.filter(w => !seen.has(w)), rnd), ...shuffle(words.filter(w => seen.has(w)), rnd)]
}
