'use client';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { Play, Users, Shield, Bot, ArrowRight, Zap, CheckCircle, Smartphone } from 'lucide-react';
import { getStats } from '@/lib/store';

const steps = [
  { icon: Smartphone, label: '闲鱼客户', desc: '发送视频需求', color: 'text-orange-300', bg: 'bg-orange-500/10' },
  { icon: Bot, label: 'AI客服', desc: '需求采集·报价', color: 'text-pink-300', bg: 'bg-pink-500/10' },
  { icon: CheckCircle, label: '自动建单', desc: '进入订单系统', color: 'text-green-300', bg: 'bg-green-500/10' },
  { icon: Users, label: '兼职接单', desc: '智能派单', color: 'text-cyan-300', bg: 'bg-cyan-500/10' },
  { icon: Play, label: '制作交付', desc: '审核·下载', color: 'text-purple-300', bg: 'bg-purple-500/10' },
  { icon: Shield, label: '平台结算', desc: '财务·统计', color: 'text-blue-300', bg: 'bg-blue-500/10' },
];

export default function HomePage() {
  const [stats, setStats] = useState({ orders: 0, income: 0, editors: 0 });
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    setLoaded(true);
    // Load real data
    const data = getStats();
    const edCount = 4; // from default editors
    // Animate up to real values
    const targetOrders = data.monthOrders;
    const targetIncome = data.totalIncome;
    let currentOrders = 0;
    let currentIncome = 0;
    const steps = Math.max(targetOrders, 20);
    let step = 0;
    const interval = setInterval(() => {
      step++;
      currentOrders = Math.min(Math.floor(targetOrders * step / steps), targetOrders);
      currentIncome = Math.min(Math.floor(targetIncome * step / steps), targetIncome);
      setStats({ orders: currentOrders, income: currentIncome, editors: Math.min(Math.floor(edCount * step / steps), edCount) });
      if (currentOrders >= targetOrders && currentIncome >= targetIncome) {
        clearInterval(interval);
      }
    }, 40);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex-1 flex flex-col items-center min-h-[calc(100vh-56px)] px-4 text-white py-8">
      <div className={'text-center mb-8 ' + (loaded ? 'animate-fade-in' : 'opacity-0')}>
        <h1 className="text-5xl md:text-7xl font-bold mb-3 text-white drop-shadow-lg tracking-tight">
          视频剪辑工作室
        </h1>
        <p className="text-base md:text-lg text-white/50 max-w-xl mx-auto">
          AI 获客 → 自动报价 → 智能派单 → 多人协作交付
        </p>
      </div>

      <div className={'flex gap-6 mb-8 text-center ' + (loaded ? 'animate-fade-in animate-fade-in-d1' : 'opacity-0')}>
        <div className="bg-white/5 rounded-xl px-5 py-3 border border-white/10">
          <p className="text-2xl font-bold text-pink-400">{stats.orders}</p>
          <p className="text-xs text-white/40">累计订单</p>
        </div>
        <div className="bg-white/5 rounded-xl px-5 py-3 border border-white/10">
          <p className="text-2xl font-bold text-green-400">¥{stats.income}</p>
          <p className="text-xs text-white/40">累计收入</p>
        </div>
        <div className="bg-white/5 rounded-xl px-5 py-3 border border-white/10">
          <p className="text-2xl font-bold text-cyan-400">{stats.editors}</p>
          <p className="text-xs text-white/40">在线兼职</p>
        </div>
      </div>

      <div className={'grid grid-cols-2 lg:grid-cols-4 gap-3 max-w-4xl w-full px-4 mb-10 ' + (loaded ? 'animate-fade-in animate-fade-in-d2' : 'opacity-0')}>
        <Link href="/ai-cs" className="group flex flex-col items-center p-5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105">
          <Bot className="w-8 h-8 mb-2 text-pink-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-sm font-semibold mb-0.5">AI 客服</h3>
          <p className="text-[10px] text-white/50 text-center">自动报价建单</p>
        </Link>
        <Link href="/orders/demo" className="group flex flex-col items-center p-5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105">
          <Users className="w-8 h-8 mb-2 text-cyan-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-sm font-semibold mb-0.5">客户端</h3>
          <p className="text-[10px] text-white/50 text-center">查订单下载</p>
        </Link>
        <Link href="/editor" className="group flex flex-col items-center p-5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105">
          <Play className="w-8 h-8 mb-2 text-green-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-sm font-semibold mb-0.5">兼职端</h3>
          <p className="text-[10px] text-white/50 text-center">接单收入</p>
        </Link>
        <Link href="/admin" className="group flex flex-col items-center p-5 rounded-2xl bg-white/10 backdrop-blur-md border border-white/20 hover:bg-white/20 transition-all duration-300 hover:scale-105">
          <Shield className="w-8 h-8 mb-2 text-purple-300 group-hover:scale-110 transition-transform" />
          <h3 className="text-sm font-semibold mb-0.5">管理端</h3>
          <p className="text-[10px] text-white/50 text-center">统计管理</p>
        </Link>
      </div>

      <div className={'max-w-4xl w-full px-4 ' + (loaded ? 'animate-fade-in animate-fade-in-d3' : 'opacity-0')}>
        <h3 className="text-xs text-white/40 text-center mb-4 flex items-center justify-center gap-2">
          <Zap className="w-3 h-3 text-pink-400" /> 系统流程 <Zap className="w-3 h-3 text-pink-400" />
        </h3>
        <div className="grid grid-cols-3 md:grid-cols-6 gap-2">
          {steps.map((s, i) => (
            <div key={i} className="relative flex flex-col items-center">
              <div className={'w-10 h-10 rounded-full flex items-center justify-center ' + s.bg + ' border border-white/10'}>
                <s.icon className={'w-4 h-4 ' + s.color} />
              </div>
              <p className="text-[10px] font-medium mt-1.5 text-white/70">{s.label}</p>
              <p className="text-[8px] text-white/30 mt-0.5 text-center leading-tight">{s.desc}</p>
              {i < steps.length - 1 && (
                <ArrowRight className="hidden md:block absolute -right-2 top-3 w-3 h-3 text-white/20" />
              )}
            </div>
          ))}
        </div>
      </div>

      <div className={'mt-auto pt-6 text-center ' + (loaded ? 'animate-fade-in animate-fade-in-d4' : 'opacity-0')}>
        <p className="text-[10px] text-white/20">AI 智能客服 · 自动化订单 · 多端协作 · 数据驱动</p>
      </div>
    </div>
  );
}
