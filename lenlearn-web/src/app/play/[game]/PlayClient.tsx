'use client'
import { Suspense, useMemo } from 'react'
import { useSearchParams } from 'next/navigation'
import { GameRunner } from '@/components/play/Runner'
import type { MatchConfig } from '@/lib/types'

function Inner({ game }: { game: string }) {
  const sp = useSearchParams()
  const config = useMemo<MatchConfig>(() => {
    const filters: Record<string, string[]> = {}
    sp.forEach((v, k) => { if (k.startsWith('f.')) filters[k.slice(2)] = v.split('~').filter(Boolean) })
    const n = Number(sp.get('n'))
    return {
      game,
      filters,
      n: [5, 10, 20].includes(n) ? n : 10,
      mode: sp.get('mode') === 'duel' ? 'duel' : 'solo',
      daily: sp.get('daily') === '1',
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [game, sp.toString()])
  return <div className="play-wrap"><GameRunner config={config} /></div>
}

export default function PlayClient({ game }: { game: string }) {
  return (
    <Suspense fallback={<div className="play-center"><div className="spinner" /></div>}>
      <Inner game={game} />
    </Suspense>
  )
}
export { PlayClient }
