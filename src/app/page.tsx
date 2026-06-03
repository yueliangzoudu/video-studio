'use client';
import Link from 'next/link';
import { Play, Users, Shield, Bot } from 'lucide-react';

export default function HomePage() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center min-h-[calc(100vh-56px)] px-4 text-white">
      <div className="text-center mb-10">
        <h1 className="text-5xl md:text-7xl font-bold mb-4 text-white drop-shadow-lg tracking-tight">
          PPT \u5de5\u4f5c\u5ba4
        </h1>
        <p className="text-lg md:text-xl text-white/60 max-w-2xl mx-auto">
          AI \u83b7\u5ba2 \u00b7 \u81ea\u52a8\u62a5\u4ef7 \u00b7 \u667a\u80fd\u6d3e\u5355 \u00b7 \u591a\u4eba\u534f\u4f5c\u4ea4\u4ed8
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 max-w-4xl w-full px-4">
        <Link href="/ai-cs" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-pink-500/10">
          <Bot className="w-10 h-10 mb-3 text-pink-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-lg font-semibold mb-1">AI \u5ba2\u670d</h3>
          <p className="text-xs text-white/50 text-center">\u81ea\u52a8\u56de\u590d \u00b7 \u9700\u6c42\u91c7\u96c6 \u00b7 \u81ea\u52a8\u62a5\u4ef7</p>
        </Link>
        <Link href="/orders/demo" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-cyan-500/10">
          <Users className="w-10 h-10 mb-3 text-cyan-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-lg font-semibold mb-1">\u5ba2\u6237\u7aef</h3>
          <p className="text-xs text-white/50 text-center">\u67e5\u770b\u8fdb\u5ea6 \u00b7 \u4e0a\u4f20\u8d44\u6599 \u00b7 \u4e0b\u8f7d\u6210\u679c</p>
        </Link>
        <Link href="/editor" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-green-500/10">
          <Play className="w-10 h-10 mb-3 text-green-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-lg font-semibold mb-1">\u517c\u804c\u7aef</h3>
          <p className="text-xs text-white/50 text-center">\u63a5\u5355 \u00b7 \u4e0a\u4f20\u6210\u679c \u00b7 \u6536\u5165\u7edf\u8ba1</p>
        </Link>
        <Link href="/admin" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-purple-500/10">
          <Shield className="w-10 h-10 mb-3 text-purple-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-lg font-semibold mb-1">\u7ba1\u7406\u7aef</h3>
          <p className="text-xs text-white/50 text-center">\u8ba2\u5355\u7ba1\u7406 \u00b7 \u6d3e\u5355 \u00b7 \u8d22\u52a1\u7edf\u8ba1</p>
        </Link>
      </div>

      <div className="mt-10 flex gap-6 text-xs text-white/30">
        <span>\u95f2\u9c7c\u63a5\u5165</span>
        <span>\u00b7</span>
        <span>AI\u81ea\u52a8\u62a5\u4ef7</span>
        <span>\u00b7</span>
        <span>\u667a\u80fd\u6d3e\u5355</span>
        <span>\u00b7</span>
        <span>\u591a\u4eba\u534f\u4f5c</span>
      </div>
    </div>
  );
}
