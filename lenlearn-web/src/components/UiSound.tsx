'use client'
import { useEffect, useRef } from 'react'
import { sfx } from '@/lib/audio'
import { useSettings } from '@/lib/store'

const INTERACTIVE = 'button:not(:disabled), a[href], [role="button"], [role="switch"], [role="tab"]'
const SKIP_TAP = '.cy-ok, .cy-pass, [data-no-tap]'

export function UiSound() {
  const [settings] = useSettings()
  const enabledRef = useRef(settings.sound)
  enabledRef.current = settings.sound

  useEffect(() => {
    let lastAt = 0
    const onDown = (e: PointerEvent) => {
      if (!enabledRef.current) return
      if (e.button !== 0 && e.pointerType === 'mouse') return
      const target = e.target as Element | null
      if (!target) return
      const el = target.closest(INTERACTIVE)
      if (!el || el.matches(SKIP_TAP) || el.closest(SKIP_TAP)) return
      const now = performance.now()
      if (now - lastAt < 45) return
      lastAt = now
      sfx('tap')
    }
    document.addEventListener('pointerdown', onDown, true)
    return () => document.removeEventListener('pointerdown', onDown, true)
  }, [])

  return null
}
