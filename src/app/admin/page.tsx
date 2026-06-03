'use client';
import { useState } from 'react';
import { BarChart3, FileText, DollarSign, Users, Package, CheckCircle, Clock, Eye, Download, TrendingUp, TrendingDown, AlertCircle, ChevronRight } from 'lucide-react';

interface OrderItem {
  id: string; client: string; type: string; pages: string; price: number; status: number; deadline: string;
}

export default function AdminPage() {
  const [tab, setTab] = useState<'dashboard' | 'orders' | 'finance'>('dashboard');
  const statuses = ['\u5f85\u63a5\u5355', '\u5236\u4f5c\u4e2d', '\u5f85\u5ba1\u6838', '\u5df2\u4ea4\u4ed8'];

  const allOrders: OrderItem[] = [
    { id: '#P024', client: '\u5c0f\u674e', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', pages: '20\u9875', price: 129, status: 0, deadline: '2026-06-05' },
    { id: '#P018', client: '\u5c0f\u738b', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', pages: '15\u9875', price: 109, status: 1, deadline: '2026-06-03' },
    { id: '#P020', client: '\u674e\u5973\u58eb', type: '\u5546\u4e1a\u8ba1\u5212\u4e66', pages: '25\u9875', price: 280, status: 2, deadline: '2026-06-04' },
    { id: '#P021', client: '\u5f20\u5148\u751f', type: '\u5de5\u4f5c\u603b\u7ed3PPT', pages: '12\u9875', price: 89, status: 1, deadline: '2026-06-03' },
    { id: '#P022', client: '\u6768\u5148\u751f', type: '\u4ea7\u54c1\u4ecb\u7ecdPPT', pages: '18\u9875', price: 159, status: 1, deadline: '2026-06-05' },
    { id: '#P025', client: '\u674e\u5973\u58eb', type: '\u5546\u4e1a\u8ba1\u5212\u4e66', pages: '30\u9875', price: 199, status: 0, deadline: '2026-06-06' },
    { id: '#P026', client: '\u5f20\u5148\u751f', type: '\u5de5\u4f5c\u603b\u7ed3PPT', pages: '10\u9875', price: 79, status: 0, deadline: '2026-06-04' },
    { id: '#P027', client: '\u738b\u5973\u58eb', type: '\u4ea7\u54c1\u4ecb\u7ecdPPT', pages: '22\u9875', price: 169, status: 0, deadline: '2026-06-07' },
  ];

  const todayOrders = allOrders.filter(o => o.status === 0).length;
  const monthOrders = allOrders.length;
  const monthIncome = allOrders.reduce((s, o) => s + o.price, 0);
  const editorCount = 4;
  const profit = monthIncome - editorCount * 40 * monthOrders / allOrders.length;
  const avgPrice = Math.round(monthIncome / monthOrders);

  const dailyData = [
    { day: '5/28', orders: 3, income: 357 },
    { day: '5/29', orders: 2, income: 218 },
    { day: '5/30', orders: 4, income: 516 },
    { day: '5/31', orders: 1, income: 89 },
    { day: '6/1', orders: 3, income: 387 },
    { day: '6/2', orders: 5, income: 637 },
    { day: '6/3', orders: 4, income: 516 },
  ];

  const maxIncome = Math.max(...dailyData.map(d => d.income));
  const maxOrders = Math.max(...dailyData.map(d => d.orders));

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-7xl mx-auto p-4 md:p-6">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <BarChart3 className="w-6 h-6 text-pink-400" /> \u7ba1\u7406\u540e\u53f0
          </h1>
          <span className="text-xs text-white/30 bg-white/5 px-3 py-1.5 rounded-full">\u6570\u636e\u5df2\u66f4\u65b0: 2026-06-03</span>
        </div>

        <div className="flex gap-2 mb-6">
          {([
            { key: 'dashboard', label: '\u6570\u636e\u770b\u677f' },
            { key: 'orders', label: '\u8ba2\u5355\u7ba1\u7406' },
            { key: 'finance', label: '\u8d22\u52a1\u7edf\u8ba1' },
          ] as const).map(t => (
            <button key={t.key} onClick={() => setTab(t.key as typeof tab)}
              className={'px-4 py-2 rounded-lg text-sm font-medium transition-all ' +
                (tab === t.key ? 'bg-pink-500 text-white shadow-lg shadow-pink-500/20' : 'bg-white/10 text-white/60 hover:text-white')}>
              {t.label}
            </button>
          ))}
        </div>

        {tab === 'dashboard' && (
          <>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
              <div className="bg-gradient-to-br from-blue-500/10 to-blue-600/5 rounded-xl p-4 border border-blue-500/10">
                <p className="text-xs text-blue-300/60 mb-1"><FileText className="w-3 h-3 inline mr-1" />\u4eca\u65e5\u8ba2\u5355</p>
                <p className="text-2xl font-bold text-blue-400">{todayOrders}</p>
                <p className="text-xs text-blue-400/60 mt-0.5 flex items-center gap-1"><TrendingUp className="w-3 h-3" />+33%</p>
              </div>
              <div className="bg-gradient-to-br from-green-500/10 to-green-600/5 rounded-xl p-4 border border-green-500/10">
                <p className="text-xs text-green-300/60 mb-1"><Package className="w-3 h-3 inline mr-1" />\u672c\u6708\u8ba2\u5355</p>
                <p className="text-2xl font-bold text-green-400">{monthOrders}</p>
                <p className="text-xs text-green-400/60 mt-0.5">\u5355</p>
              </div>
              <div className="bg-gradient-to-br from-pink-500/10 to-purple-500/5 rounded-xl p-4 border border-pink-500/10">
                <p className="text-xs text-pink-300/60 mb-1"><DollarSign className="w-3 h-3 inline mr-1" />\u672c\u6708\u6536\u5165</p>
                <p className="text-2xl font-bold text-pink-400">\u00a5{monthIncome}</p>
                <p className="text-xs text-pink-400/60 mt-0.5">\u5e73\u5747 \u00a5{avgPrice}/\u5355</p>
              </div>
              <div className="bg-gradient-to-br from-purple-500/10 to-purple-600/5 rounded-xl p-4 border border-purple-500/10">
                <p className="text-xs text-purple-300/60 mb-1"><Users className="w-3 h-3 inline mr-1" />\u517c\u804c\u4eba\u6570</p>
                <p className="text-2xl font-bold text-purple-400">{editorCount}</p>
                <p className="text-xs text-purple-400/60 mt-0.5">\u4eba</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
                <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-green-400" />\u8fd1\u671f\u6536\u5165\u8d8b\u52bf</h3>
                <div className="flex items-end gap-2 h-32">
                  {dailyData.map((d, i) => (
                    <div key={i} className="flex-1 flex flex-col items-center gap-1">
                      <span className="text-xs text-white/30">{d.income}</span>
                      <div className="w-full bg-white/5 rounded-t-sm relative" style={{ height: '100px' }}>
                        <div className="absolute bottom-0 w-full bg-gradient-to-t from-pink-500 to-purple-500 rounded-t-sm transition-all"
                          style={{ height: (d.income / maxIncome) * 100 + '%' }} />
                      </div>
                      <span className="text-xs text-white/40">{d.day.slice(3)}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
                <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><Package className="w-4 h-4 text-blue-400" />\u8ba2\u5355\u72b6\u6001\u5206\u5e03</h3>
                <div className="space-y-3">
                  {statuses.map((s, i) => {
                    const count = allOrders.filter(o => o.status === i).length;
                    const pct = Math.round(count / allOrders.length * 100);
                    const colors = ['bg-yellow-400', 'bg-blue-400', 'bg-purple-400', 'bg-green-400'];
                    return (
                      <div key={i}>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-white/60">{s}</span>
                          <span className="text-white/40">{count}\u5355 ({pct}%)</span>
                        </div>
                        <div className="w-full h-2 bg-white/5 rounded-full overflow-hidden">
                          <div className={'h-full rounded-full ' + colors[i]} style={{ width: pct + '%' }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-sm font-semibold flex items-center gap-2"><Clock className="w-4 h-4 text-pink-400" />\u6700\u65b0\u8ba2\u5355</h3>
                <button onClick={() => setTab('orders')} className="text-xs text-pink-300 hover:text-pink-200 flex items-center gap-1">\u67e5\u770b\u5168\u90e8 <ChevronRight className="w-3 h-3" /></button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-white/40 border-b border-white/5">
                      <th className="text-left py-2 font-normal">\u8ba2\u5355\u53f7</th>
                      <th className="text-left py-2 font-normal">\u5ba2\u6237</th>
                      <th className="text-left py-2 font-normal">\u7c7b\u578b</th>
                      <th className="text-right py-2 font-normal">\u91d1\u989d</th>
                      <th className="text-right py-2 font-normal">\u72b6\u6001</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allOrders.slice(0, 5).map(o => (
                      <tr key={o.id} className="border-b border-white/5 hover:bg-white/5">
                        <td className="py-2.5 text-white/60">{o.id}</td>
                        <td className="py-2.5">{o.client}</td>
                        <td className="py-2.5 text-white/60">{o.type}</td>
                        <td className="py-2.5 text-right text-pink-300">\u00a5{o.price}</td>
                        <td className="py-2.5 text-right">
                          <span className={'px-2 py-0.5 rounded text-xs ' + [
                            'bg-yellow-500/20 text-yellow-300',
                            'bg-blue-500/20 text-blue-300',
                            'bg-purple-500/20 text-purple-300',
                            'bg-green-500/20 text-green-300'
                          ][o.status]}>{statuses[o.status]}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {tab === 'orders' && (
          <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
            <h3 className="text-sm font-semibold mb-4">\u5168\u90e8\u8ba2\u5355\u5217\u8868</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-white/40 border-b border-white/5">
                    <th className="text-left py-2 font-normal">\u8ba2\u5355\u53f7</th>
                    <th className="text-left py-2 font-normal">\u5ba2\u6237</th>
                    <th className="text-left py-2 font-normal">\u7c7b\u578b</th>
                    <th className="text-left py-2 font-normal">\u9875\u6570</th>
                    <th className="text-left py-2 font-normal">\u622a\u6b62</th>
                    <th className="text-right py-2 font-normal">\u91d1\u989d</th>
                    <th className="text-right py-2 font-normal">\u72b6\u6001</th>
                    <th className="text-right py-2 font-normal">\u64cd\u4f5c</th>
                  </tr>
                </thead>
                <tbody>
                  {allOrders.map(o => (
                    <tr key={o.id} className="border-b border-white/5 hover:bg-white/5">
                      <td className="py-3 text-white/60">{o.id}</td>
                      <td className="py-3">{o.client}</td>
                      <td className="py-3 text-white/60">{o.type}</td>
                      <td className="py-3 text-white/60">{o.pages}</td>
                      <td className="py-3 text-white/60">{o.deadline}</td>
                      <td className="py-3 text-right text-pink-300">\u00a5{o.price}</td>
                      <td className="py-3 text-right">
                        <span className={'px-2 py-0.5 rounded text-xs ' + [
                          'bg-yellow-500/20 text-yellow-300',
                          'bg-blue-500/20 text-blue-300',
                          'bg-purple-500/20 text-purple-300',
                          'bg-green-500/20 text-green-300'
                        ][o.status]}>{statuses[o.status]}</span>
                      </td>
                      <td className="py-3 text-right">
                        <button className="text-xs text-pink-300 hover:text-pink-200 px-2 py-1 rounded hover:bg-pink-500/10">\u7f16\u8f91</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'finance' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5 space-y-4">
              <h3 className="text-sm font-semibold flex items-center gap-2"><DollarSign className="w-4 h-4 text-pink-400" />\u6536\u5165\u6982\u89c8</h3>
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-green-500/5 rounded-lg p-3 border border-green-500/10">
                  <p className="text-xs text-green-300/60">\u672c\u6708\u8425\u4e1a\u989d</p>
                  <p className="text-xl font-bold text-green-400">\u00a5{monthIncome}</p>
                </div>
                <div className="bg-red-500/5 rounded-lg p-3 border border-red-500/10">
                  <p className="text-xs text-red-300/60">\u517c\u804c\u6210\u672c</p>
                  <p className="text-xl font-bold text-red-400">\u00a5{monthIncome - Math.round(profit)}</p>
                </div>
                <div className="bg-blue-500/5 rounded-lg p-3 border border-blue-500/10">
                  <p className="text-xs text-blue-300/60">\u6d01\u5229\u6da6</p>
                  <p className="text-xl font-bold text-blue-400">\u00a5{Math.round(profit)}</p>
                </div>
                <div className="bg-purple-500/5 rounded-lg p-3 border border-purple-500/10">
                  <p className="text-xs text-purple-300/60">\u5229\u6da6\u7387</p>
                  <p className="text-xl font-bold text-purple-400">{Math.round(profit / monthIncome * 100)}%</p>
                </div>
              </div>
            </div>
            <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
              <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><TrendingDown className="w-4 h-4 text-red-400" />\u6210\u672c\u5206\u6790</h3>
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-white/60">\u517c\u804c\u62bd\u6210 (40%)</span>
                    <span className="text-red-300">\u00a5{monthIncome - Math.round(profit)}</span>
                  </div>
                  <div className="w-full h-2 bg-white/5 rounded-full"><div className="bg-red-500 h-full rounded-full" style={{width:'40%'}} /></div>
                </div>
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-white/60">\u5e73\u53f0\u7eaf\u5229\u6da6 (60%)</span>
                    <span className="text-blue-300">\u00a5{Math.round(profit)}</span>
                  </div>
                  <div className="w-full h-2 bg-white/5 rounded-full"><div className="bg-blue-500 h-full rounded-full" style={{width:'60%'}} /></div>
                </div>
                <div className="pt-2 border-t border-white/5">
                  <p className="text-xs text-white/30">\u5e73\u5747\u6bcf\u5355\u6210\u672c: \u00a5{Math.round((monthIncome - profit) / monthOrders)} | \u5e73\u5747\u6bcf\u5355\u5229\u6da6: \u00a5{Math.round(profit / monthOrders)}</p>
                </div>
              </div>
            </div>
            <div className="md:col-span-2 bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5">
              <h3 className="text-sm font-semibold mb-4 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-green-400" />\u8fd1\u671f\u6536\u5165\u8d8b\u52bf</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-white/40 border-b border-white/5">
                      <th className="text-left py-2 font-normal">\u65e5\u671f</th>
                      <th className="text-left py-2 font-normal">\u8ba2\u5355\u6570</th>
                      <th className="text-right py-2 font-normal">\u6536\u5165</th>
                      <th className="text-right py-2 font-normal">\u5355\u4ef7</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dailyData.map((d, i) => (
                      <tr key={i} className="border-b border-white/5">
                        <td className="py-2.5">{d.day}</td>
                        <td className="py-2.5">{d.orders}</td>
                        <td className="py-2.5 text-right text-pink-300">\u00a5{d.income}</td>
                        <td className="py-2.5 text-right text-white/60">\u00a5{Math.round(d.income / d.orders)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
