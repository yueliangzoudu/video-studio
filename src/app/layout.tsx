import type { Metadata } from 'next';
import './globals.css';
import Navbar from '@/components/Navbar';
import AnimeBackground from '@/components/AnimeBackground';
import { ToastProvider } from '@/components/Toast';

export const metadata: Metadata = { title: '\u89c6\u9891\u526a\u8f91\u5de5\u4f5c\u5ba4' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="min-h-full bg-black text-white antialiased">
        <AnimeBackground />
        <ToastProvider>
          <Navbar />
          <main className="relative z-10">{children}</main>
        </ToastProvider>
      </body>
    </html>
  );
}
