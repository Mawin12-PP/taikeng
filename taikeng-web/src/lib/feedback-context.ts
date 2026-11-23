'use client'
import { useSyncExternalStore } from 'react'

/* What the player is looking at right now. The game runner publishes it, the feedback button reads it when sending. */
export type QuestionCtx = {
  gameId: string
  gameTitle: string
  qid: string
  index: number // 1-based
  total: number
  phase: string
  prompt: string
  text?: string
  sub?: string
  media?: string // image or audio source, helps find the exact item
  inputType: string
  answer: string // correct answer shown on reveal
  hintsUsed: number
}

let current: QuestionCtx | null = null
const subs = new Set<() => void>()

export function setQuestionCtx(c: QuestionCtx | null) {
  current = c
  subs.forEach(f => f())
}
export const getQuestionCtx = () => current

function subscribe(f: () => void) {
  subs.add(f)
  return () => { subs.delete(f) }
}
export function useQuestionCtx(): QuestionCtx | null {
  return useSyncExternalStore(subscribe, getQuestionCtx, () => null)
}
