import { PartyScreen } from '@/components/party/PartyScreen'

export const metadata = { title: 'จอกลาง · เล่นพร้อมกัน' }

export default async function PartyScreenPage({ searchParams }: { searchParams: Promise<{ room?: string }> }) {
  const { room } = await searchParams
  return <PartyScreen initialCode={room ?? ''} />
}
