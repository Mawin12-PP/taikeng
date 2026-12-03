import type { FC } from 'react'
import type { GameLogic } from '@/lib/bg/types'
import type { PhoneProps, ScreenProps } from './ui'
import codenames from './games/codenames'
import hues from './games/hues'
import insider from './games/insider'
import coup from './games/coup'
import onenight from './games/onenight'
import werewolf from './games/werewolf'
import avalon from './games/avalon'
import blades from './games/blades'
import poker from './games/poker'

export type GameMod = {
  logic: GameLogic
  Screen: FC<ScreenProps>
  Phone: FC<PhoneProps>
  howto: string[]
  needsWords?: boolean
  /** a JSON word list made for this game ({ easy: [], hard: [] }), handed to setup as data.sets */
  wordsFile?: string
  /** who should scan the QR, when it is not everyone */
  joinNote?: string
  /** devices may join while the game runs; they get the same private view */
  anyJoin?: boolean
  /** shown in lists but not playable yet */
  soon?: boolean
  /** secret roles: the game opens with everyone looking at their own card; the screen starts it with a Ready button */
  look?: boolean
  /** what the narrator voice says for this moment of the game ('' = nothing); the host adds the time left */
  narrate?: (g: any, name: (id: string) => string) => string
}

const SOON = new Set<string>() // ids of games listed but not playable yet
export const GAMES: GameMod[] = [codenames, hues, insider, coup, onenight, werewolf, avalon, blades, poker]
  .map(g => (SOON.has(g.logic.id) ? { ...g, soon: true } : g))
export const gameById = (id: string | null | undefined) => GAMES.find(g => g.logic.id === id)
