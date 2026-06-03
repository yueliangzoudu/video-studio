'use client';
import { useState } from 'react';
import { Package, TrendingUp, DollarSign, CheckCircle, Clock, Star, ChevronRight, Award } from 'lucide-react';

type Order = { id: string; client: string; type: string; deadline: string; status: string; price: number };

export default function EditorPage() {
  const [tab, setTab] = useState<'available' | 'myorders' | 'history'>('available');

  const availableOrders: Order[] = [
    { id: '#P024', client: '\u5c0f\u674e', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', deadline: '2026-06-05', status: '\u5f85\u63a5\u5355', price: 129 },
    { id: '#P025', client: '\u674e\u5973\u58eb', type: '\u5546\u4e1a\u8ba1\u5212\u4e66', deadline: '2026-06-06', status: '\u5f85\u63a5\u5355', price: 199 },
    { id: '#P026', client: '\u5f20\u5148\u751f', type: '\u5de5\u4f5c\u603b\u7ed3PPT', deadline: '2026-06-04', status: '\u5f85\u63a5\u5355', price: 89 },
    { id: '#P027', client: '\u738b\u5973\u58eb', type: '\u4ea7\u54c1\u4ecb\u7ecdPPT', deadline: '2026-06-07', status: '\u5f85\u63a5\u5355', price: 159 },
  ];

  const myOrders: Order[] = [
    { id: '#P018', client: '\u5c0f\u738b', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', deadline: '2026-06-03', status: '\u5236\u4f5c\u4e2d', price: 129 },
    { id: '#P020', client: '\u674e\u5973\u58eb', type: '\u5a5a\u793c\u89c6\u9891', deadline: '2026-06-04', status: '\u5f85\u5ba1\u6838', price: 280 },
    { id: '#P022', client: '\u6768\u5148\u751f', type: '\u4ea7\u54c1\u4ecb\u7ecdPPT', deadline: '2026-06-05', status: '\u5236\u4f5c\u4e2d', price: 159 },
  ];

  const historyOrders: Order[] = [
    { id: '#P001', client: '\u5c0f\u674e', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', deadline: '2026-05-28', status: '\u5df2\u4ea4\u4ed8', price: 129 },
    { id: '#P003', client: '\u5f20\u5973\u58eb', type: '\u5de5\u4f5c\u603b\u7ed3PPT', deadline: '2026-05-25', status: '\u5df2\u4ea4\u4ed8', price: 89 },
    { id: '#P005', client: '\u674e\u5148\u751f', type: '\u5546\u4e1a\u8ba1\u5212\u4e66', deadline: '2026-05-22', status: '\u5df2\u4ea4\u4ed8', price: 199 },
    { id: '#P008', client: '\u5c0f\u738b', type: '\u4ea7\u54c1\u4ecb\u7ecdPPT', deadline: '2026-05-20', status: '\u5df2\u4ea4\u4ed8', price: 159 },
    { id: '#P010', client: '\u5f20\u5148\u751f', type: '\u6bd5\u4e1a\u7b54\u8fa9PPT', deadline: '2026-05-18', status: '\u5df2\u4ea4\u4ed8', price: 139 },
  ];

  const monthIncome = historyOrders.reduce((sum, o) => sum + o.price, 0) + myOrders.reduce((sum, o) => sum + o.price, 0);
  const monthCompleted = historyOrders.length;
  const avgRating = 4.8;

  const statusColors: Record<string, string> = {
    '\u5f85\u63a5\u5355': 'bg-yellow-500/20 text-yellow-300',
    '\u5236\u4f5c\u4e2d': 'bg-blue-500/20 text-blue-300',
    '\u5f85\u5ba1\u6838': 'bg-purple-500/20 text-purple-300',
    '\u5df2\u4ea4\u4ed8': 'bg-green-500/20 text-green-300',
  };

  const statusDot: Record<string, string> = {
    '\u5f85\u63a5\u5355': 'bg-yellow-400',
    '\u5236\u4f5c\u4e2d': 'bg-blue-400',
    '\u5f85\u5ba1\u6838': 'bg-purple-400',
    '\u5df2\u4ea4\u4ed8': 'bg-green-400',
  };

  const renderOrderCard = (o: Order) => (
    <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm hover:bg-white/15 transition-all cursor-pointer border border-white/5">
      <div className="flex justify-between items-start mb-2">
        <div>
          <p className="font-medium">{o.client} - {o.type}</p>
          <p className="text-xs text-white/40 mt-0.5">{o.id}</p>
        </div>
        <span className={'px-2 py-0.5 rounded text-xs font-medium flex items-center gap-1 ' + (statusColors[o.status] || '')}>
          <span className={'w-1.5 h-1.5 rounded-full ' + (statusDot[o.status] || 'bg-white/30')} />
          {o.status}
        </span>
      </div>
      <div className="flex justify-between text-sm">
        <span className="text-white/50"><Clock className="w-3 h-3 inline mr-1" />{o.deadline}</span>
        <span className="text-pink-300 font-medium">\u00a5{o.price}</span>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-4xl mx-auto p-4 md:p-6">
        <h1 className="text-2xl font-bold mb-6 flex items-center gap-2">
          <Award className="w-6 h-6 text-pink-400" /> \u517c\u804c\u5de5\u4f5c\u53f0
        </h1>

        <div className="grid grid-cols-3 gap-3 mb-6">
          <div className="bg-gradient-to-br from-green-500/10 to-emerald-500/10 rounded-xl p-4 border border-green-500/10">
            <p className="text-xs text-white/40 mb-1"><CheckCircle className="w-3 h-3 inline mr-1" />\u672c\u6708\u5b8c\u6210</p>
            <p className="text-2xl font-bold text-green-400">{monthCompleted}</p>
            <p className="text-xs text-green-400/60 mt-0.5">\u5355</p>
          </div>
          <div className="bg-gradient-to-br from-pink-500/10 to-purple-500/10 rounded-xl p-4 border border-pink-500/10">
            <p className="text-xs text-white/40 mb-1"><DollarSign className="w-3 h-3 inline mr-1" />\u672c\u6708\u6536\u5165</p>
            <p className="text-2xl font-bold text-pink-400">\u00a5{monthIncome}</p>
            <p className="text-xs text-pink-400/60 mt-0.5">\u5143</p>
          </div>
          <div className="bg-gradient-to-br from-yellow-500/10 to-orange-500/10 rounded-xl p-4 border border-yellow-500/10">
            <p className="text-xs text-white/40 mb-1"><Star className="w-3 h-3 inline mr-1" />\u8bc4\u5206</p>
            <p className="text-2xl font-bold text-yellow-400">{avgRating}</p>
            <p className="text-xs text-yellow-400/60 mt-0.5">\u2605 \u2605 \u2605 \u2605 \u2605</p>
          </div>
        </div>

        <div className="flex gap-2 mb-4">
          {([
            { key: 'available', label: '\u53ef\u63a5\u8ba2\u5355' },
            { key: 'myorders', label: '\u6211\u7684\u8ba2\u5355' },
            { key: 'history', label: '\u5386\u53f2\u8bb0\u5f55' },
          ] as const).map(t => (
            <button
              key={t.key}
              onClick={() => setTab(t.key as typeof tab)}
              className={'px-4 py-2 rounded-lg text-sm font-medium transition-all ' +
                (tab === t.key ? 'bg-pink-500 text-white shadow-lg shadow-pink-500/20' : 'bg-white/10 text-white/60 hover:text-white hover:bg-white/20')}
            >
              {t.label}
              {t.key === 'available' && <span className="ml-1.5 px-1.5 py-0.5 bg-pink-500/30 text-xs rounded-full">{availableOrders.length}</span>}
            </button>
          ))}
        </div>

        <div className="space-y-3">
          {tab === 'available' && (availableOrders.length ? availableOrders.map(renderOrderCard) : (
            <div className="text-center py-16 text-white/30">
              <Package className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p>\u6682\u65e0\u53ef\u63a5\u8ba2\u5355</p>
            </div>
          ))}
          {tab === 'myorders' && (myOrders.length ? myOrders.map(renderOrderCard) : (
            <div className="text-center py-16 text-white/30">
              <TrendingUp className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p>\u6682\u65e0\u8fdb\u884c\u4e2d\u7684\u8ba2\u5355</p>
            </div>
          ))}
          {tab === 'history' && (
            <>
              {historyOrders.map(renderOrderCard)}
              <div className="text-center text-xs text-white/20 pt-2">
                \u5171 {historyOrders.length} \u5355\u5386\u53f2\u8bb0\u5f55
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
