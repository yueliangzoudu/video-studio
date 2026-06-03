'use client';
import { useState, useEffect } from "react";
import Link from "next/link";
import { Play, Users, Shield, Sparkles, Bot } from "lucide-react";

const animeImages = ["/images/bg1.svg","/images/bg2.svg","/images/bg3.svg","/images/bg4.svg","/images/bg5.svg"];

export default function HomePage() {
  const [bgIndex, setBgIndex] = useState(0);
  const [prevBgIndex, setPrevBgIndex] = useState(0);
  const [isVisible, setIsVisible] = useState(true);

  useEffect(() => {
    const t = setInterval(() => {
      setPrevBgIndex(bgIndex);
      setIsVisible(false);
      setTimeout(() => {
        setBgIndex(p => (p + 1) % 5);
        setIsVisible(true);
      }, 1500);
    }, 7000);
    return () => clearInterval(t);
  }, [bgIndex]);

  const particles = Array.from({length: 30}, (_, i) => ({
    id: i,
    left: Math.random() * 100,
    delay: Math.random() * 10,
    size: Math.random() * 4 + 2,
    duration: Math.random() * 10 + 10,
  }));

  return (
    <>
      <div className="fixed inset-0 z-0">
        <div className="anime-bg" style={{ backgroundImage: 'url(' + animeImages[prevBgIndex] + ')', opacity: isVisible ? 0 : 1, zIndex: 0 }} />
        <div className="anime-bg" style={{ backgroundImage: 'url(' + animeImages[bgIndex] + ')', opacity: isVisible ? 1 : 0, zIndex: 1 }} />
        <div className="anime-overlay" />
      </div>
      <div className="particles">
        {particles.map(p => (
          <div key={p.id} className="particle" style={{ left: p.left + '%', width: p.size + 'px', height: p.size + 'px', animationDelay: p.delay + 's', animationDuration: p.duration + 's' }} />
        ))}
      </div>

      <main className="relative z-10 flex-1 flex flex-col items-center justify-center px-4 text-white min-h-screen">
        <div className="text-center mb-8">
          <h1 className="text-5xl md:text-7xl font-bold mb-4 text-white drop-shadow-lg tracking-tight">
            PPT 工作室
          </h1>
          <p className="text-lg md:text-xl text-white/60 max-w-2xl mx-auto">
            AI 获客 · 自动报价 · 智能派单 · 多人协作
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 max-w-4xl w-full px-4">
          <Link href="/ai-cs" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-pink-500/10">
            <Bot className="w-8 h-8 mb-3 text-pink-300 group-hover:scale-110 transition-transform" />
            <h3 className="text-base font-semibold mb-1">AI 客服</h3>
            <p className="text-xs text-white/50 text-center">自动回复 · 需求采集 · 自动报价</p>
          </Link>
          <Link href="/orders/demo" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-cyan-500/10">
            <Users className="w-8 h-8 mb-3 text-cyan-300 group-hover:scale-110 transition-transform" />
            <h3 className="text-base font-semibold mb-1">客户端</h3>
            <p className="text-xs text-white/50 text-center">查看进度 · 上传资料 · 下载成果</p>
          </Link>
          <Link href="/editor" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-green-500/10">
            <Play className="w-8 h-8 mb-3 text-green-300 group-hover:scale-110 transition-transform" />
            <h3 className="text-base font-semibold mb-1">兼职端</h3>
            <p className="text-xs text-white/50 text-center">接单 · 上传成果 · 收入统计</p>
          </Link>
          <Link href="/admin" className="group flex flex-col items-center p-6 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105 hover:shadow-xl hover:shadow-purple-500/10">
            <Shield className="w-8 h-8 mb-3 text-purple-300 group-hover:scale-110 transition-transform" />
            <h3 className="text-base font-semibold mb-1">管理端</h3>
            <p className="text-xs text-white/50 text-center">订单管理 · 派单 · 财务统计</p>
          </Link>
        </div>

        <div className="mt-8 flex gap-6 text-xs text-white/30">
          <span>闲鱼接入</span>
          <span>·</span>
          <span>AI自动报价</span>
          <span>·</span>
          <span>智能派单</span>
          <span>·</span>
          <span>多人协作</span>
        </div>
      </main>
    </>
  );
}
