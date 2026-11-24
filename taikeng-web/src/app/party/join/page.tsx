import { Player } from '@/components/bg/Player'

export const metadata = { title: 'เข้าห้อง · บอร์ดเกม' }

export default async function BgJoinPage({ searchParams }: { searchParams: Promise<{ room?: string; seat?: string; name?: string }> }) {
  const { room, seat, name } = await searchParams
  return <Player room={room ?? ''} seat={seat} autoName={name} />
}
