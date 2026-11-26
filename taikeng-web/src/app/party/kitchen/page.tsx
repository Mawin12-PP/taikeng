import { KitchenGame } from '@/components/kitchen/Game'
import { LabPad } from '@/components/kitchen/Lab'

export const metadata = { title: 'เกมครัว' }
export const viewport = { width: 'device-width', initialScale: 1, maximumScale: 1, userScalable: false, viewportFit: 'cover' }

// no ?pad=  -> shared screen (lobby with QR, then the game)
// ?pad=ABCD -> phone joystick for that room
export default async function KitchenPage({ searchParams }: { searchParams: Promise<{ pad?: string }> }) {
  const code = ((await searchParams).pad ?? '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 4)
  return code.length === 4 ? <LabPad code={code} /> : <KitchenGame />
}
