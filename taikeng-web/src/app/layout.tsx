import type { Metadata, Viewport } from 'next'
import './globals.css'
import './theme-c4.css'
import './bg.css'
import { FeedbackButton } from '@/components/FeedbackButton'
import { UiSound } from '@/components/UiSound'
import { ThemeSync } from '@/components/ThemeSync'
import { ScrollAssist } from '@/components/ScrollAssist'

export const metadata: Metadata = {
  title: 'ทายเก่ง · เกมความรู้',
  description: 'เกมความรู้ 8 หมวด ภูมิศาสตร์ รถไฟฟ้า เพลง โลโก้ อังกฤษ เล่นฟรีบนมือถือ ไอแพด และคอม',
  referrer: 'no-referrer',
}
const MIGRATE_KEYS = `try{var s=localStorage;Object.keys(s).forEach(function(k){if(/^ll[.-]/.test(k)){var n='tk'+k.slice(2);if(s.getItem(n)===null)s.setItem(n,s.getItem(k));s.removeItem(k)}})}catch(e){}`

// apply the saved color theme before the first paint, so the page never flashes the other palette
const APPLY_THEME = `try{var t=JSON.parse(localStorage.getItem('tk.settings')||'{}').theme;if(t==='soft')document.documentElement.dataset.theme='soft'}catch(e){}`

export const viewport: Viewport = { width: 'device-width', initialScale: 1, viewportFit: 'cover', themeColor: '#FFF6E0' }

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="th" suppressHydrationWarning>
      <head>
        {/* one-time move of saved data from the old LenLearn keys (ll.x, ll-x) to tk.x, tk-x; runs before the app reads storage */}
        <script dangerouslySetInnerHTML={{ __html: MIGRATE_KEYS }} />
        <script dangerouslySetInnerHTML={{ __html: APPLY_THEME }} />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600&family=Figtree:wght@400;500;600;700&family=Anuphan:wght@400;500;600;700&family=Mitr:wght@400;500;600&family=Martian+Mono:wght@400;500&display=swap"
        />
      </head>
      <body>
        <UiSound />
        <ThemeSync />
        <ScrollAssist />
        {children}
        <FeedbackButton />
      </body>
    </html>
  )
}
