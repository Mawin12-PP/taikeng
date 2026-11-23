import { notFound } from 'next/navigation'
import { GamesBrowser } from '@/components/GamesBrowser'
import { OPEN_CATS } from '@/lib/games'
import type { Category } from '@/lib/types'

export function generateStaticParams() {
  return OPEN_CATS.map(category => ({ category }))
}

export default async function CategoryPage({ params }: { params: Promise<{ category: string }> }) {
  const { category } = await params
  if (!(OPEN_CATS as string[]).includes(category)) notFound()
  return <GamesBrowser category={category as Category} />
}
