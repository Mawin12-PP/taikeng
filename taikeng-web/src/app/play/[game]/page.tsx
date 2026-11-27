import { notFound } from 'next/navigation'
import { PlayClient } from './PlayClient'
import { GAMES } from '@/lib/games'

export function generateStaticParams() {
  return GAMES.filter(g => g.status === 'live' && !g.href).map(g => ({ game: g.id }))
}

export default async function PlayPage({ params }: { params: Promise<{ game: string }> }) {
  const { game } = await params
  if (!GAMES.some(g => g.id === game && g.status === 'live' && !g.href)) notFound()
  return <PlayClient game={game} />
}
