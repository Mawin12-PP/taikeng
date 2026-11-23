'use client'
import { useEffect } from 'react'
import { useSettings } from '@/lib/store'

const BAR: Record<string, string> = { bright: '#FFF6E0', soft: '#F4F0E8' }

/** Keeps <html data-theme> and the browser bar color in step with the color theme chosen in Me. */
export function ThemeSync() {
  const [s] = useSettings()
  const theme = s.theme ?? 'bright'
  useEffect(() => {
    const el = document.documentElement
    if (theme === 'soft') el.dataset.theme = 'soft'
    else delete el.dataset.theme
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', BAR[theme] ?? BAR.bright)
  }, [theme])
  return null
}
