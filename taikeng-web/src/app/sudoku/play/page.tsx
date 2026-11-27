'use client'
import { Suspense, useMemo } from 'react'
import { useSearchParams } from 'next/navigation'
import { SudokuPlay } from '@/components/sudoku/SudokuPlay'
import { parseKey } from '@/lib/sudoku/catalog'

function Inner() {
  const sp = useSearchParams()
  // ?k=<puzzle key>, e.g. d:9:2026-11-27:e or f:samurai:3
  const ref = useMemo(() => parseKey(sp.get('k') ?? ''), [sp])
  return <SudokuPlay refFromUrl={ref} />
}

export default function Page() {
  return <Suspense fallback={<div className="play-center"><div className="spinner" /></div>}><Inner /></Suspense>
}
