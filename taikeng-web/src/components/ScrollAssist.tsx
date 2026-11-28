'use client'
import { useEffect } from 'react'

const SKIP_TOUCH = '.map-svg.world, .map-svg.thai-pin, .metro, .mc-chip, input[type="range"]'
const SKIP_WHEEL = '.map-svg.world, .map-svg.thai-pin, .metro, input[type="range"]'

function isScrollableY(el: Element | null): el is HTMLElement {
  if (!(el instanceof HTMLElement)) return false
  if (el.clientHeight <= 0 || el.scrollHeight <= el.clientHeight + 1) return false
  const ov = getComputedStyle(el).overflowY
  return ov === 'auto' || ov === 'scroll' || ov === 'overlay'
}

function canScrollY(el: HTMLElement, dy: number): boolean {
  if (!isScrollableY(el)) return false
  if (dy < 0) return el.scrollTop > 0
  if (dy > 0) return el.scrollTop + el.clientHeight < el.scrollHeight - 1
  return false
}

function findScrollableAncestor(target: Element, stopAt: Element): HTMLElement | null {
  let cur: Element | null = target
  while (cur && cur !== stopAt) {
    if (isScrollableY(cur)) return cur
    cur = cur.parentElement
  }
  return null
}

function playTargets(wrap: Element, x: number, y: number): HTMLElement[] {
  const stage = wrap.querySelector('.play-stage')
  const ans = wrap.querySelector('.play-answer')
  const dd = wrap.querySelector('.dd')
  const ansRect = ans?.getBoundingClientRect()
  const stageRect = stage?.getBoundingClientRect()
  // Stacked mode puts .play-answer below .play-stage; landscape 2-col puts .play-answer on the right.
  const stacked = !ansRect || !stageRect || ansRect.top >= stageRect.bottom - 4
  const inAnsBand = !!ansRect && (stacked ? y >= ansRect.top : x >= ansRect.left && y >= ansRect.top)
  const list = inAnsBand ? [dd, ans, stage] : [stage, dd, ans]
  return list.filter((el): el is HTMLElement => isScrollableY(el))
}

function pickTarget(list: HTMLElement[], dy: number): HTMLElement | null {
  return list.find(el => canScrollY(el, dy)) ?? list[0] ?? null
}

/**
 * Lets mouse-wheel / trackpad and touch-drag gestures outside centered modal sheets,
 * play columns, and result cards scroll the active content area seamlessly instead of dead-stopping.
 */
export function ScrollAssist() {
  useEffect(() => {
    let drag: { candidates: HTMLElement[]; startY: number; lastY: number; moved: boolean } | null = null
    let suppressClickUntil = 0

    const onWheel = (e: WheelEvent) => {
      if (e.defaultPrevented || e.ctrlKey) return
      if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return
      const dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaMode === 2 ? e.deltaY * window.innerHeight : e.deltaY
      if (!dy) return
      const target = e.target instanceof Element ? e.target : null
      if (!target) return

      // 1. Any modal overlay (.sheet / .dialog): never scroll background page behind it,
      //    and scroll .sheet even when the pointer is outside the centered 520px box.
      const overlays = document.querySelectorAll('.overlay')
      const overlay = overlays.length ? overlays[overlays.length - 1] : null
      if (overlay) {
        if (overlay.contains(target) && findScrollableAncestor(target, overlay)) return
        e.preventDefault()
        const sheet = overlay.querySelector('.sheet')
        if (isScrollableY(sheet)) sheet.scrollTop += dy
        return
      }

      // 2. Active play or result screen (.play-wrap)
      const wrap = document.querySelector('.play-wrap')
      if (!wrap) return
      if (target.closest(SKIP_WHEEL)) return

      const review = wrap.querySelector('.result .review')
      if (review) {
        if (!isScrollableY(review) || review.contains(target)) return
        e.preventDefault()
        review.scrollTop += dy
        return
      }

      // Question / reveal phase
      if (wrap.contains(target) && findScrollableAncestor(target, wrap)) return
      const t = pickTarget(playTargets(wrap, e.clientX, e.clientY), dy)
      if (t) {
        e.preventDefault()
        t.scrollTop += dy
      }
    }

    const onTouchStart = (e: TouchEvent) => {
      drag = null
      if (e.touches.length !== 1) return
      const touch = e.touches[0]
      const target = e.target instanceof Element ? e.target : null
      if (!target) return

      const overlays = document.querySelectorAll('.overlay')
      const overlay = overlays.length ? overlays[overlays.length - 1] : null
      if (overlay) {
        // Inside a scrollable sheet/dropdown: let native touch scroll work; outside .sheet: forward drag to .sheet
        if (overlay.contains(target) && findScrollableAncestor(target, overlay)) return
        const sheet = overlay.querySelector('.sheet')
        drag = { candidates: isScrollableY(sheet) ? [sheet] : [], startY: touch.clientY, lastY: touch.clientY, moved: false }
        return
      }

      const wrap = document.querySelector('.play-wrap')
      if (!wrap || target.closest(SKIP_TOUCH)) return

      const review = wrap.querySelector('.result .review')
      if (review) {
        if (!isScrollableY(review) || review.contains(target)) return
        drag = { candidates: [review], startY: touch.clientY, lastY: touch.clientY, moved: false }
        return
      }

      if (wrap.contains(target) && findScrollableAncestor(target, wrap)) return
      const candidates = playTargets(wrap, touch.clientX, touch.clientY)
      if (candidates.length) {
        drag = { candidates, startY: touch.clientY, lastY: touch.clientY, moved: false }
      }
    }

    const onTouchMove = (e: TouchEvent) => {
      if (!drag || e.touches.length !== 1) return
      const y = e.touches[0].clientY
      if (!drag.moved) {
        if (Math.abs(y - drag.startY) < 6) return
        drag.moved = true
      }
      e.preventDefault()
      const dy = drag.lastY - y
      const t = pickTarget(drag.candidates, dy)
      if (t) t.scrollTop += dy
      drag.lastY = y
    }

    const onTouchEnd = () => {
      if (drag?.moved) suppressClickUntil = Date.now() + 250
      drag = null
    }

    const onClickCapture = (e: MouseEvent) => {
      if (Date.now() < suppressClickUntil) {
        e.stopPropagation()
        e.preventDefault()
      }
    }

    window.addEventListener('wheel', onWheel, { passive: false })
    window.addEventListener('touchstart', onTouchStart, { passive: true })
    window.addEventListener('touchmove', onTouchMove, { passive: false })
    window.addEventListener('touchend', onTouchEnd, { passive: true })
    window.addEventListener('touchcancel', onTouchEnd, { passive: true })
    window.addEventListener('click', onClickCapture, true)
    return () => {
      window.removeEventListener('wheel', onWheel)
      window.removeEventListener('touchstart', onTouchStart)
      window.removeEventListener('touchmove', onTouchMove)
      window.removeEventListener('touchend', onTouchEnd)
      window.removeEventListener('touchcancel', onTouchEnd)
      window.removeEventListener('click', onClickCapture, true)
    }
  }, [])

  return null
}
