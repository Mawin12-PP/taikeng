'use client'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Icon } from './Icon'
import { DecoBackground } from './Deco'
import { useWallet } from '@/lib/store'

const TABS = [
  { href: '/', label: 'หน้าแรก', icon: 'home' },
  { href: '/games', label: 'เกม', icon: 'game' },
  { href: '/chayen', label: 'ทายคำ', icon: 'phone' },
  { href: '/party', label: 'ปาร์ตี้', icon: 'users' },
  { href: '/me', label: 'ฉัน', icon: 'user' },
]

function active(path: string, href: string) {
  return href === '/' ? path === '/' : path === href || path.startsWith(href + '/')
}

export function Logo() {
  return (
    <Link href="/" className="logo" aria-label="ทายเก่ง หน้าแรก">
      <span className="logo-mark" />ทายเก่ง
    </Link>
  )
}

export function Chrome({ children }: { children: React.ReactNode }) {
  const path = usePathname()
  const [w] = useWallet()
  return (
    <>
      <a className="skip-link" href="#main">ข้ามไปเนื้อหา</a>
      <DecoBackground />
      <header className="topnav">
        <div className="wrap topnav-in">
          <Logo />
          <nav className="tabs-top" aria-label="เมนูหลัก">
            {TABS.map(t => (
              <Link key={t.href} href={t.href} aria-current={active(path, t.href) ? 'page' : undefined}>
                <Icon name={t.icon} size={16} />{t.label}
              </Link>
            ))}
          </nav>
          <span className="token" role="status" aria-label={'Token ของฉัน ' + w.balance}>
            <span className="coin"><Icon name="coins" size={16} /></span>{w.balance}
          </span>
        </div>
      </header>
      <main id="main" className="page wrap">{children}</main>
      <nav className="tabs-bottom" aria-label="เมนูหลัก">
        {TABS.map(t => (
          <Link key={t.href} href={t.href} aria-current={active(path, t.href) ? 'page' : undefined}>
            <Icon name={t.icon} size={20} />{t.label}
          </Link>
        ))}
      </nav>
    </>
  )
}
