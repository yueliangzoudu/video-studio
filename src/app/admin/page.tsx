'use client';
import { useState, useEffect } from 'react';
import { BarChart3, FileText, DollarSign, Users, Package, CheckCircle, Clock, Eye, Download, TrendingUp, TrendingDown, AlertCircle, Search, Filter, UserCheck, Shield, X } from 'lucide-react';
import { getStats, getEditors, updateOrder, addMessage } from '@/lib/store';

const statuses = ['待接单', '制作中', '待审核', '已交付'];

export default function AdminPage() {
  const [tab, setTab] = useState<'dashboard' | 'orders' | 'finance' | 'editors' | 'disputes'>('dashboard');
  const [stats, setStats] = useState(getStats());
  const [editors, setEditors] = useState(getEditors());
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<number | null>(null);
  const [selectedOrder, setSelectedOrder] = useState<any>(null);

  // Refresh data periodically
  useEffect(() => {
    const interval = setInterval(() => {
      setStats(getStats());
      setEditors(getEditors());
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const filteredOrders = stats.allOrders.filter(o => {
    if (statusFilter !== null && o.status !== statusFilter) return false;
    if (searchQuery && !o.id.includes(searchQuery) && !o.client.includes(searchQuery)) return false;
    return true;
  });

  const disputeOrders: any[] = stats.allOrders.filter((o: any) => o.disputed);

  const maxIncome = Math.max(...stats.allOrders.filter(o => o.status === 3).reduce((acc: any, o: any) => {
    const day = o.deliveredAt || o.createdAt.slice(0, 10);
    const existing = acc.find((a: any) => a.day === day);
    if (existing) existing.income += o.price;
    else acc.push({ day, income: o.price, orders: 1 });
    return acc;
  }, [] as any[]).map((d: any) => d.income), 0);

  const dailyStats = stats.allOrders.reduce((acc: any, o) => {
    const day = (o.deliveredAt || o.createdAt).slice(0, 10);
    if (!acc[day]) acc[day] = { orders: 0, income: 0 };
    acc[day].orders++;
    if (o.status === 3) acc[day].income += o.price;
    return acc;
  }, {} as Record<string, { orders: number; income: number }>);

  const dailyData: {day:string;orders:number;income:number}[] = Object.entries(dailyStats).slice(-7).map(([day, d]: [string, any]) => ({ day, orders: d.orders, income: d.income }));
  const maxChartIncome = dailyData.length ? Math.max(...dailyData.map(d => d.income)) : 1;

  const profit = stats.totalIncome - editors.filter(e => e.active).reduce((s, e) => s + e.monthIncome * 0.4, 0);

  // Export to CSV
  const exportToCSV = (type: string) => {
    const orders = stats.allOrders;
    if (type === "orders") {
      const headers = "订单号,客户,类型,页数,风格,价格,状态,创建时间,截止时间,需求\n";
      const rows = orders.map((o: any) =>
        o.id + "," + o.client + "," + o.vtype + "," + o.pages + "," + o.style + "," + o.price + "," + statuses[o.status] + "," + o.createdAt + "," + o.deadline + "," + (o.description || "").replace(/\n/g, " ")
      ).join("\n");
      const bom = "\uFEFF";
      const blob = new Blob([bom + headers + rows], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "orders_" + new Date().toISOString().slice(0, 10) + ".csv";
      a.click();
      URL.revokeObjectURL(url);
    } else if (type === "finance") {
      const incomeOrders = orders.filter((o: any) => o.status === 3);
      const totalIncome = incomeOrders.reduce((s: number, o: any) => s + (o.price || 0), 0);
      const totalCost = editors.filter((e: any) => e.active).reduce((s: number, e: any) => s + (e.monthIncome || 0) * 0.4, 0);
      const headers = "项目,金额\n";
      const rows = "总收入," + totalIncome + "\n总成本," + totalCost + "\n利润," + (totalIncome - totalCost);
      const blob = new Blob([headers + rows], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "finance_" + new Date().toISOString().slice(0, 10) + ".csv";
      a.click();
      URL.revokeObjectURL(url);
    }
  };

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-7xl mx-auto p-4 md:p-6">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <BarChart3 className="w-6 h-6 text-pink-400" /> 管理后台
          </h1>
          <span className="text-xs text-white/30 bg-white/5 px-3 py-1.5 rounded-full">实时数据</span>
        </div>

        {/* Tabs */}
        <div className="flex gap-2 mb-6 flex-wrap">
          {([
            { key: 'dashboard', label: '数据看板', icon: BarChart3 },
            { key: 'orders', label: '订单管理', icon: Package },
            { key: 'finance', label: '财务统计', icon: DollarSign },
            { key: 'editors', label: '兼职管理', icon: Users },
            { key: 'disputes', label: '纠纷处理', icon: AlertCircle },
          ] as const).map(t => (
            <button key={t.key} onClick={() => setTab(t.key as typeof tab)}
              className={'px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-1.5 ' +
                (tab === t.key ? 'bg-pink-500 text-white shadow-lg shadow-pink-500/20' : 'bg-white/10 text-white/60 hover:text-white')}>
              <t.icon className="w-4 h-4" /> {t.label}
              {t.key === 'disputes' && disputeOrders.length > 0 && <span className="ml-1 px-1.5 py-0.5 bg-red-500 text-white text-[10px] rounded-full">{disputeOrders.length}</span>}
            </button>
          ))}
        </div>

        {/* ==================== Dashboard ==================== */}
        {tab === 'dashboard' && (
          <>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
              <div className="bg-gradient-to-br from-blue-500/10 to-blue-600/5 rounded-xl p-4 border border-blue-500/10">
                <p className="text-xs text-blue-300/60 mb-1"><FileText className="w-3 h-3 inline mr-1" />今日订单</p>
                <p className="text-2xl font-bold text-blue-400">{stats.pending}</p>
                <p className="text-xs text-blue-400/60 mt-0.5">待派单</p>
              </div>
              <div className="bg-gradient-to-br from-green-500/10 to-green-600/5 rounded-xl p-4 border border-green-500/10">
                <p className="text-xs text-green-300/60 mb-1"><Package className="w-3 h-3 inline mr-1" />本月订单</p>
                <p className="text-2xl font-bold text-green-400">{stats.monthOrders}</p>
                <p className="text-xs text-green-400/60 mt-0.5">单</p>
              </div>
              <div className="bg-gradient-to-br from-pink-500/10 to-purple-600/5 rounded-xl p-4 border border-pink-500/10">
                <p className="text-xs text-pink-300/60 mb-1"><DollarSign className="w-3 h-3 inline mr-1" />本月收入</p>
                <p className="text-2xl font-bold text-pink-400">¥{stats.totalIncome}</p>
                <p className="text-xs text-pink-400/60 mt-0.5">营业额</p>
              </div>
              <div className="bg-gradient-to-br from-cyan-500/10 to-teal-600/5 rounded-xl p-4 border border-cyan-500/10">
                <p className="text-xs text-cyan-300/60 mb-1"><Users className="w-3 h-3 inline mr-1" />活跃兼职</p>
                <p className="text-2xl font-bold text-cyan-400">{editors.filter(e => e.active).length}</p>
                <p className="text-xs text-cyan-400/60 mt-0.5">人</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
                <h3 className="text-sm font-semibold mb-3">订单状态分布</h3>
                <div className="space-y-3">
                  {statuses.map((s, i) => {
                    const count = [stats.pending, stats.inProgress, stats.review, stats.delivered][i];
                    const pct = stats.monthOrders ? Math.round(count / stats.monthOrders * 100) : 0;
                    const colors = ['bg-blue-500', 'bg-pink-500', 'bg-purple-500', 'bg-green-500'];
                    return (
                      <div key={i}>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="text-white/60">{s}</span>
                          <span className="text-white/80">{count}单 ({pct}%)</span>
                        </div>
                        <div className="w-full h-2 bg-white/5 rounded-full">
                          <div className={'h-full rounded-full transition-all ' + colors[i]} style={{ width: pct + '%' }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5 md:col-span-2">
                <h3 className="text-sm font-semibold mb-3">近7日收入趋势</h3>
                <div className="flex items-end gap-2 h-32">
                  {dailyData.map((d, i) => (
                    <div key={i} className="flex-1 flex flex-col items-center gap-1">
                      <span className="text-xs text-pink-300 font-medium">¥{d.income}</span>
                      <div className="w-full bg-white/5 rounded-t-lg relative" style={{ height: '100%' }}>
                        <div className="absolute bottom-0 w-full bg-gradient-to-t from-pink-500 to-purple-500 rounded-t-lg transition-all"
                          style={{ height: maxChartIncome > 0 ? (d.income / maxChartIncome) * 100 + '%' : '0%' }} />
                      </div>
                      <span className="text-[10px] text-white/30">{d.day.slice(5)}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </>
        )}

        {/* ==================== Orders ==================== */}
        {tab === 'orders' && (
          <div className="bg-white/10 rounded-xl backdrop-blur-sm border border-white/5">
            <div className="p-4 border-b border-white/5 flex flex-wrap gap-2 items-center">
              <div className="flex items-center gap-2 flex-1 min-w-[200px]">
                <Search className="w-4 h-4 text-white/30" />
                <input value={searchQuery} onChange={e => setSearchQuery(e.target.value)}
                  placeholder="搜索订单号或客户名..." className="bg-white/5 rounded-lg px-3 py-1.5 text-sm outline-none flex-1" />
              </div>
              <div className="flex gap-1">
                <button onClick={() => setStatusFilter(null)}
                  className={'px-2 py-1 rounded text-xs ' + (statusFilter === null ? 'bg-pink-500 text-white' : 'bg-white/10 text-white/60')}>全部</button>
                {statuses.map((s, i) => (
                  <button key={i} onClick={() => setStatusFilter(i)}
                    className={'px-2 py-1 rounded text-xs ' + (statusFilter === i ? 'bg-pink-500 text-white' : 'bg-white/10 text-white/60')}>{s}</button>
                ))}
              </div>
            </div>
            <div className="flex gap-2 items-center px-4 pb-2">
              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>
              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-white/40 border-b border-white/5">
                    <th className="text-left py-3 px-4 font-normal">订单号</th>
                    <th className="text-left py-3 px-4 font-normal">客户</th>
                    <th className="text-left py-3 px-4 font-normal">类型</th>
                    <th className="text-left py-3 px-4 font-normal">状态</th>
                    <th className="text-right py-3 px-4 font-normal">金额</th>
                    <th className="text-right py-3 px-4 font-normal">操作</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredOrders.map((o, i) => (
                    <tr key={i} className={'border-b border-white/5 hover:bg-white/5 cursor-pointer ' + (o.disputed ? 'bg-red-500/5' : '')}
                      onClick={() => setSelectedOrder(o)}>
                      <td className="py-3 px-4">{o.id}</td>
                      <td className="py-3 px-4">{o.client}</td>
                      <td className="py-3 px-4">{o.vtype} ({o.duration})</td>
                      <td className="py-3 px-4">
                        <span className={'px-2 py-0.5 rounded text-xs ' + (
                          o.status === 0 ? 'bg-blue-500/20 text-blue-300' :
                          o.status === 1 ? 'bg-pink-500/20 text-pink-300' :
                          o.status === 2 ? 'bg-purple-500/20 text-purple-300' :
                          'bg-green-500/20 text-green-300')}><select value={o.status} onChange={e => { updateOrder(o.id, { status: parseInt(e.target.value) }); setStats(getStats()); }} className={"text-xs px-1 py-0.5 rounded bg-white/10 border border-white/10 outline-none cursor-pointer"} onClick={e => e.stopPropagation()}>{statuses.map((s, i) => <option key={i} value={i}>{s}</option>)}</select></span>
                        {o.disputed && <span className="ml-1 px-1.5 py-0.5 bg-red-500/20 text-red-300 text-[10px] rounded">纠纷</span>}
                      </td>
                      <td className="py-3 px-4 text-right text-pink-300">¥{o.price}</td>
                      <td className="py-3 px-4 text-right">
                        <button onClick={(e) => { e.stopPropagation(); setSelectedOrder(o); }}
                          className="px-2 py-1 bg-white/10 rounded text-xs hover:bg-white/20"><Eye className="w-3 h-3 inline mr-1" />详情</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {filteredOrders.length === 0 && (
                <div className="text-center py-12 text-white/30">
                  <Package className="w-10 h-10 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">暂无匹配订单</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ==================== Finance ==================== */}
        {tab === 'finance' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5 space-y-4">
              <h3 className="text-sm font-semibold flex items-center gap-2"><DollarSign className="w-4 h-4 text-pink-400" />收入概览</h3>
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-green-500/5 rounded-lg p-3 border border-green-500/10">
                  <p className="text-xs text-green-300/60">本月营业额</p>
                  <p className="text-xl font-bold text-green-400">¥{stats.totalIncome}</p>
                </div>
                <div className="bg-red-500/5 rounded-lg p-3 border border-red-500/10">
                  <p className="text-xs text-red-300/60">兼职成本</p>
                  <p className="text-xl font-bold text-red-400">¥{stats.totalIncome - Math.round(profit)}</p>
                </div>
                <div className="bg-blue-500/5 rounded-lg p-3 border border-blue-500/10">
                  <p className="text-xs text-blue-300/60">净利润</p>
                  <p className="text-xl font-bold text-blue-400">¥{Math.round(profit)}</p>
                </div>
                <div className="bg-purple-500/5 rounded-lg p-3 border border-purple-500/10">
                  <p className="text-xs text-purple-300/60">利润率</p>
                  <p className="text-xl font-bold text-purple-400">{stats.totalIncome > 0 ? Math.round(profit / stats.totalIncome * 100) : 0}%</p>
                </div>
              </div>
            </div>
            <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
              <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><TrendingDown className="w-4 h-4 text-red-400" />成本分析</h3>
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-white/60">兼职抽成 (40%)</span>
                    <span className="text-red-300">¥{stats.totalIncome - Math.round(profit)}</span>
                  </div>
                  <div className="w-full h-2 bg-white/5 rounded-full"><div className="bg-red-500 h-full rounded-full" style={{ width: '40%' }} /></div>
                </div>
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-white/60">平台纯利润 (60%)</span>
                    <span className="text-blue-300">¥{Math.round(profit)}</span>
                  </div>
                  <div className="w-full h-2 bg-white/5 rounded-full"><div className="bg-blue-500 h-full rounded-full" style={{ width: '60%' }} /></div>
                </div>
                <div className="pt-2 border-t border-white/5">
                  <p className="text-xs text-white/30">平均每单: ¥{stats.monthOrders > 0 ? Math.round(stats.totalIncome / stats.monthOrders) : 0} | 总订单: {stats.monthOrders}</p>
                </div>
              </div>
            </div>
            <div className="md:col-span-2 bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
              <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-green-400" />近期收入趋势</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-white/40 border-b border-white/5">
                      <th className="text-left py-2 font-normal">日期</th>
                      <th className="text-left py-2 font-normal">订单数</th>
                      <th className="text-right py-2 font-normal">收入</th>
                      <th className="text-right py-2 font-normal">单均价</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dailyData.map((d, i) => (
                      <tr key={i} className="border-b border-white/5">
                        <td className="py-2.5">{d.day}</td>
                        <td className="py-2.5">{d.orders}</td>
                        <td className="py-2.5 text-right text-pink-300">¥{d.income}</td>
                        <td className="py-2.5 text-right text-white/60">¥{d.orders > 0 ? Math.round(d.income / d.orders) : 0}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* ==================== Editors ==================== */}
        {tab === 'editors' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {editors.map((e, i) => (
              <div key={i} className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className={'w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold ' +
                      (e.active ? 'bg-pink-500/20 text-pink-300' : 'bg-white/5 text-white/30')}>
                      {e.name.charAt(0)}
                    </div>
                    <div>
                      <p className="font-medium text-sm">{e.name}</p>
                      <p className="text-xs text-white/40">ID: {e.id}</p>
                    </div>
                  </div>
                  <span className={'px-2 py-0.5 rounded text-xs ' + (e.active ? 'bg-green-500/20 text-green-300' : 'bg-white/10 text-white/30')}>
                    {e.active ? '活跃' : '不活跃'}
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="bg-white/5 rounded-lg p-2">
                    <p className="text-lg font-bold text-green-400">{e.completedOrders}</p>
                    <p className="text-[10px] text-white/40">完成单</p>
                  </div>
                  <div className="bg-white/5 rounded-lg p-2">
                    <p className="text-lg font-bold text-pink-400">¥{e.monthIncome}</p>
                    <p className="text-[10px] text-white/40">收入</p>
                  </div>
                  <div className="bg-white/5 rounded-lg p-2">
                    <p className="text-lg font-bold text-cyan-400">{e.rating}</p>
                    <p className="text-[10px] text-white/40">评分</p>
                  </div>
                </div>
                <p className="text-xs text-white/30 mt-2">加入时间: {e.joinedAt}</p>
              </div>
            ))}
          </div>
        )}

        {/* ==================== Disputes ==================== */}
        {tab === 'disputes' && (
          <div className="space-y-3">
            {disputeOrders.length > 0 ? disputeOrders.map((o, i) => (
              <div key={i} className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-red-500/20">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <AlertCircle className="w-5 h-5 text-red-400" />
                    <h3 className="font-semibold">{o.id} - {o.client}</h3>
                  </div>
                  <span className="px-2 py-0.5 bg-orange-500/20 text-orange-300 rounded text-xs">待处理</span>
                </div>
                <div className="bg-white/5 rounded-lg p-3 mb-3">
                  <p className="text-xs text-white/40 mb-1">纠纷原因</p>
                  <p className="text-sm">{o.disputeReason}</p>
                </div>
                <div className="flex gap-2">
                  <button onClick={() => {
                    addMessage({ orderId: o.id, role: 'system', text: '仲裁结果：已协商解决，订单继续制作' });
                    updateOrder(o.id, { disputed: false });
                    setStats(getStats());
                  }} className="px-4 py-2 bg-green-500/20 text-green-300 rounded-lg text-xs hover:bg-green-500/30">
                    <CheckCircle className="w-3 h-3 inline mr-1" />协商解决
                  </button>
                  <button onClick={() => {
                    addMessage({ orderId: o.id, role: 'system', text: '仲裁结果：已退款处理，订单已取消' });
                    updateOrder(o.id, { disputed: false, status: 0, disputeStatus: 'resolved' });
                    setStats(getStats());
                  }} className="px-4 py-2 bg-red-500/20 text-red-300 rounded-lg text-xs hover:bg-red-500/30">
                    <X className="w-3 h-3 inline mr-1" />退款处理
                  </button>
                  <button onClick={() => setSelectedOrder(o)} className="px-4 py-2 bg-white/10 rounded-lg text-xs hover:bg-white/20">
                    <Eye className="w-3 h-3 inline mr-1" />查看详情
                  </button>
                </div>
              </div>
            )) : (
              <div className="text-center py-16 text-white/30">
                <Shield className="w-12 h-12 mx-auto mb-3 opacity-50" />
                <p className="text-sm">暂无纠纷订单</p>
                <p className="text-xs text-white/20 mt-1">所有订单运行正常</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Order Detail Modal */}
      {selectedOrder && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setSelectedOrder(null)}>
          <div className="bg-gray-900 rounded-2xl p-5 max-w-md w-full mx-4 border border-white/10" onClick={e => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-semibold">{selectedOrder.id}</h3>
              <button onClick={() => setSelectedOrder(null)}><X className="w-4 h-4 text-white/40" /></button>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-white/40">客户</span><span>{selectedOrder.client}</span></div>
              <div className="flex justify-between"><span className="text-white/40">类型</span><span>{selectedOrder.vtype} ({selectedOrder.duration})</span></div>
              <div className="flex justify-between"><span className="text-white/40">风格</span><span>{selectedOrder.style}</span></div>
              <div className="flex justify-between"><span className="text-white/40">状态</span><span className={'px-2 py-0.5 rounded text-xs ' + (
                selectedOrder.status === 0 ? 'bg-blue-500/20 text-blue-300' :
                selectedOrder.status === 1 ? 'bg-pink-500/20 text-pink-300' :
                selectedOrder.status === 2 ? 'bg-purple-500/20 text-purple-300' :
                'bg-green-500/20 text-green-300')}>{statuses[selectedOrder.status]}</span></div>
              <div className="flex justify-between"><span className="text-white/40">金额</span><span className="text-pink-300 font-bold">¥{selectedOrder.price}</span></div>
              <div className="flex justify-between"><span className="text-white/40">截止</span><span>{selectedOrder.deadline}</span></div>
              <div className="flex justify-between"><span className="text-white/40">创建</span><span>{selectedOrder.createdAt}</span></div>
              {selectedOrder.description && (
                <div className="pt-2 border-t border-white/5">
                  <p className="text-xs text-white/40 mb-1">需求说明</p>
                  <p className="text-sm">{selectedOrder.description}</p>
                </div>
              )}
              {selectedOrder.disputed && (
                <div className="pt-2 border-t border-white/5">
                  <p className="text-xs text-red-400 mb-1">纠纷原因</p>
                  <p className="text-sm">{selectedOrder.disputeReason}</p>
                </div>
              )}
            </div>
            <div className="mt-4">
              {/* Quick actions */}
              {selectedOrder.status === 0 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 1 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-pink-500 rounded-xl text-sm font-medium mb-2">手动派单</button>
              )}
              {selectedOrder.status === 1 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 2 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-purple-500 rounded-xl text-sm font-medium mb-2">提交审核</button>
              )}
              {selectedOrder.status === 2 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 3 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-green-500 rounded-xl text-sm font-medium mb-2">标记交付</button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
