import { TestTable } from '@/components/bg/TestTable'

export const metadata = { title: 'โต๊ะทดสอบ · บอร์ดเกม' }

export default async function BgTestPage({ searchParams }: { searchParams: Promise<{ room?: string; n?: string }> }) {
  const { room, n } = await searchParams
  return <TestTable room={room ?? ''} n={Number(n) || 6} />
}
