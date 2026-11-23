'use client'
import { useEffect, useState } from 'react'
import QRCode from 'qrcode'

// QR code drawn in the browser as SVG markup, so no image request leaves the page
export function QrCode({ text, size = 200, label }: { text: string; size?: number; label: string }) {
  const [svg, setSvg] = useState('')
  useEffect(() => {
    let alive = true
    QRCode.toString(text, { type: 'svg', margin: 1, errorCorrectionLevel: 'M', color: { dark: '#121310', light: '#FFFFFF' } })
      .then(s => { if (alive) setSvg(s) })
      .catch(() => { if (alive) setSvg('') })
    return () => { alive = false }
  }, [text])
  return <div className="party-qr" role="img" aria-label={label} style={{ width: size, height: size }} dangerouslySetInnerHTML={{ __html: svg }} />
}
