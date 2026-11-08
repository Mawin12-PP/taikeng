import { notFound } from 'next/navigation'
import { GamesBrowser } from '@/components/GamesBrowser'
import { CATS } from '@/lib/games'
import type { Category } from '@/lib/types'

export function generateStaticParams() {
  return Object.keys(CATS).map(category => ({ category }))
}

export default async function CategoryPage({ params }: { params: Promise<{ category: string }> }) {
  const { category } = await params
  if (!(category in CATS)) notFound()
  return <GamesBrowser category={category as Category} />
}
