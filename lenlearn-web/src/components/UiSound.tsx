'use client'
import { useEffect, useRef } from 'react'
import { playTap, type TapStyle } from '@/lib/audio'
import { useSettings } from '@/lib/store'

const INTERACTIVE = 'button:not(:disabled), a[href], [role="button"], [role="switch"], [role="tab"]'
const SKIP_TAP = '.cy-ok, .cy-pass, [data-no-tap]'

export function UiSound() {
  const [settings] = useSettings()
  const ref = useRef<{ sound: boolean; tapStyle: TapStyle }>({ sound: settings.sound, tapStyle: settings.tapStyle ?? 'click' })
  ref.current = { sound: settings.sound, tapStyle: settings.tapStyle ?? 'click' }

  useEffect(() => {
    let lastAt = 0
    const onDown = (e: PointerEvent) => {
      if (!ref.current.sound || ref.current.tapStyle === 'off') return
      if (e.button !== 0 && e.pointerType === 'mouse') return
      const target = e.target as Element | null
      if (!target) return
      const el = target.closest(INTERACTIVE)
      if (!el || el.matches(SKIP_TAP) || el.closest(SKIP_TAP)) return
      const now = performance.now()
      if (now - lastAt < 45) return
      lastAt = now
      playTap(ref.current.tapStyle)
    }
    document.addEventListener('pointerdown', onDown, true)
    return () => document.removeEventListener('pointerdown', onDown, true)
  }, [])

  return null
}
