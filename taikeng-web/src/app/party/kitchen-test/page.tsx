import { KitchenLab } from '@/components/kitchen/Lab'

export const metadata = { title: 'ทดสอบจอยครัว' }
export const viewport = { width: 'device-width', initialScale: 1, maximumScale: 1, userScalable: false, viewportFit: 'cover' }

// no ?pad=  -> shared screen (shows the room code and QR)
// ?pad=ABCD -> phone joystick for that room
export default async function KitchenTestPage({ searchParams }: { searchParams: Promise<{ pad?: string }> }) {
  const { pad } = await searchParams
  return <KitchenLab pad={pad} />
}
