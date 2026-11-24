import { Host } from '@/components/bg/Host'

export const metadata = { title: 'จอกลาง · บอร์ดเกม' }

export default async function BgHostPage({ searchParams }: { searchParams: Promise<{ game?: string }> }) {
  const { game } = await searchParams
  return <Host game={game} />
}
