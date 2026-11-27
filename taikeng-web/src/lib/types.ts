export type Option = { value: string; label: string; sub?: string; aliases?: string[]; flag?: string; group?: string } // group: search input offers a filter by it (music: artist)

export type Hint = {
  text?: string
  eliminate?: boolean // choice games: drop one wrong choice
  toChoices?: string[] // typing games: swap to multiple choice
  reveal?: 'first' | 'edges' // typing games: show letters of the pattern
  zoomOut?: boolean
  clip?: boolean // play a 2 second excerpt
  solo?: boolean // mashup: allow playing each song alone
  pan?: boolean // mashup: song 1 left speaker, song 2 right speaker
  boost?: boolean // picture reveal: reveal more
  easier?: boolean
  unmute?: boolean // video: unmute clip
  unblur?: boolean // video: remove blur filter
  listen?: number // step-up music: this hint lets the clip play this many seconds
}

export type Stage = {
  prompt: string
  text?: string
  sub?: string
  image?: string
  imageClass?: 'flag' | 'photo' | 'logo'
  zoom?: { level: number; x: number; y: number }
  silhouette?: boolean
  imageAtHint?: number
  swatches?: string[]
  audio?: { src: string; rate?: number; start?: number; dur?: number; reverse?: boolean; local?: string; steps?: number[] } // steps: step-up music, the clip length for each hint level
  video?: { yt: string; start: number; dur: number; startPct?: number; muted?: boolean; filter?: string; mirror?: boolean; maskBottom?: boolean }
  mix?: [string, string]
  mixWin?: { start: number; dur: number }
  mixLocal?: [string, string]
  clip?: string
  reveal?: { mode: 'jigsaw' | 'unblur' | 'zoom'; seed: number }
  tts?: { text: string; lang: string; rate?: number; pitch?: number }
  note?: string
  strip?: { color: string; items: { label: string | null; cur?: boolean }[] } // a stretch of a metro line; label null = the station to guess
}

export type InputSpec =
  | { type: 'search'; options: Option[]; placeholder?: string }
  | { type: 'typing'; length?: number; placeholder?: string }
  | { type: 'choice'; choices: string[]; swatch?: boolean; covers?: string[] }
  | { type: 'hangman'; word: string }
  | { type: 'letters'; letters: string[]; length: number }
  | { type: 'order'; blocks: string[] }
  | { type: 'search2'; options: Option[]; placeholder?: string }
  | { type: 'chain'; start: string; end: string; mode?: 'province' | 'country'; names?: Record<string, string> }
  | { type: 'pin'; lat: number; lon: number; label: string; thai?: boolean }
  | { type: 'metro'; stations: MetroStation[]; color: string; line: string }

export type MetroStation = { id: string; th: string; color: string; ix: string[]; x: number; y: number }

export type WordleRow = { title: string; cells: { k: string; v: string; s: 'g' | 'y' | 'x' }[] }

export type Question = {
  id: string
  stage: Stage
  input: InputSpec
  answers: string[] // accepted raw values (normalised on compare)
  reveal: { answer: string; note?: string; image?: string }
  hints: [Hint, Hint]
  attempts?: number
  feedback?: (value: string) => string | null
  wordle?: { cols: string[]; grade: (value: string) => WordleRow | null }
  split?: boolean // each correct answer is worth half
  spell?: boolean // typing: each try shows the letters in the right place; the score follows how many letters were found
}

export type FilterDef = {
  key: string
  label: string
  options: { value: string; label: string }[]
  test: (item: any, value: string) => boolean
  search?: { of: (item: any) => string; placeholder: string } // many values (music artists): a search box instead of chips, values come from the pool
  only?: string // filters with the same tag are either/or: picking in one clears the others (music: artist or genre)
}

export type Category = 'geo' | 'transit' | 'music' | 'logo' | 'word' | 'skill' | 'other'

export type GameDef = {
  id: string
  category: Category
  title: string
  tagline: string
  icon: string
  status: 'live' | 'soon'
  soonReason?: string
  timer: number
  input: 'search' | 'typing' | 'choice' | 'drag' | 'hangman' | 'map'
  how: string
  filters?: FilterDef[]
  href?: string // own page instead of the quiz runner (sudoku)
  load?: () => Promise<{ pool: any[]; ctx: any }>
  build?: (pool: any[], ctx: any, n: number, rnd: () => number, sel?: Record<string, string[]>) => Question[]
}

export type MatchConfig = {
  game: string
  filters: Record<string, string[]>
  n: number
  mode: 'solo' | 'duel'
}
