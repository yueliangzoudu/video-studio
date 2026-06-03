'use client';
import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Bot, Users, Play, Shield, Home, Menu, X } from 'lucide-react';

const navItems = [
  { href: '/', label: '首页', icon: Home },
  { href: '/ai-cs', label: 'AI客服', icon: Bot },
  { href: '/orders/demo', label: '客户端', icon: Users },
  { href: '/editor', label: '兼职端', icon: Play },
  { href: '/admin', label: '管理端', icon: Shield },
];

export default function Navbar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-black/60 backdrop-blur-xl border-b border-white/10">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-14">
          <Link href="/" className="flex items-center gap-2 text-white font-bold text-lg">
            <span className="bg-gradient-to-r from-pink-400 to-purple-400 bg-clip-text text-transparent">PPT</span>
            <span className="text-white/70">工作室</span>
          </Link>

          <div className="hidden md:flex items-center gap-1">
            {navItems.map(item => {
              const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={'flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm transition-all ' +
                    (isActive
                      ? 'bg-pink-500/20 text-pink-300 border border-pink-500/20'
                      : 'text-white/60 hover:text-white hover:bg-white/5')
                    }
                >
                  <item.icon className="w-4 h-4" />
                  {item.label}
                </Link>
              );
            })}
          </div>

          <button onClick={() => setOpen(!open)} className="md:hidden p-2 text-white/60 hover:text-white">
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {open && (
          <div className="md:hidden pb-3 space-y-1">
            {navItems.map(item => {
              const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setOpen(false)}
                  className={'flex items-center gap-2 px-3 py-2.5 rounded-lg text-sm ' +
                    (isActive ? 'bg-pink-500/20 text-pink-300' : 'text-white/60 hover:text-white hover:bg-white/5')}
                >
                  <item.icon className="w-4 h-4" />
                  {item.label}
                </Link>
              );
            })}
          </div>
        )}
      </div>
    </nav>
  );
}
