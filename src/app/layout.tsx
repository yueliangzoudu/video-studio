import type { Metadata } from 'next';
import './globals.css';
import Navbar from '@/components/Navbar';

export const metadata: Metadata = { title: 'PPT 工作室' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="min-h-full bg-black text-white antialiased">
        <Navbar />
        {children}
      </body>
    </html>
  );
}
