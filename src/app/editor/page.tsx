'use client';
import { useState, useCallback } from 'react';
import { Package, TrendingUp, DollarSign, CheckCircle, Clock, Award, X } from 'lucide-react';

interface Order {
  id: string; client: string; vtype: string; deadline: string; status: string; price: number;
}

const initialAvailable: Order[] = [
  { id: '#V024', client: '小李', vtype: '短视频', deadline: '2026-06-05', status: '待接单', price: 79 },
  { id: '#V025', client: '李女士', vtype: '婚礼视频', deadline: '2026-06-06', status: '待接单', price: 229 },
  { id: '#V026', client: '张先生', vtype: '宣传片', deadline: '2026-06-04', status: '待接单', price: 169 },
  { id: '#V027', client: '王女士', vtype: '产品展示', deadline: '2026-06-07', status: '待接单', price: 119 },
];

const initialMyOrders: Order[] = [
  { id: '#V018', client: '小王', vtype: '短视频', deadline: '2026-06-03', status: '制作中', price: 89 },
  { id: '#V020', client: '李女士', vtype: '婚礼视频', deadline: '2026-06-04', status: '待审核', price: 280 },
];

const historyOrders: Order[] = [
  { id: '#V001', client: '小李', vtype: '短视频', deadline: '2026-05-28', status: '已交付', price: 79 },
  { id: '#V003', client: '张女士', vtype: '宣传片', deadline: '2026-05-25', status: '已交付', price: 169 },
  { id: '#V005', client: '李先生', vtype: '婚礼视频', deadline: '2026-05-22', status: '已交付', price: 229 },
  { id: '#V008', client: '小王', vtype: '产品展示', deadline: '2026-05-20', status: '已交付', price: 119 },
];

export default function EditorPage() {
  const [tab, setTab] = useState<'available' | 'myorders' | 'history'>('available');
  const [available, setAvailable] = useState<Order[]>(initialAvailable);
  const [myOrders, setMyOrders] = useState<Order[]>(initialMyOrders);
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [toast, setToast] = useState<{ msg: string } | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast({ msg });
    setTimeout(() => setToast(null), 2500);
  }, []);

  const handleAccept = (id: string) => {
    const order = available.find(o => o.id === id);
    if (!order) return;
    setAvailable(prev => prev.filter(o => o.id !== id));
    setMyOrders(prev => [...prev, { ...order, status: '制作中' }]);
    setConfirmId(null);
    showToast('接单成功！开始制作吧');
  };

  const monthIncome = [...historyOrders, ...myOrders].reduce((s, o) => s + o.price, 0);

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-3xl mx-auto p-4 md:p-6">
        <h1 className="text-xl font-bold mb-5 flex items-center gap-2">
          <Award className="w-5 h-5 text-pink-400" /> 兼职工作台
        </h1>

        <div className="grid grid-cols-2 gap-3 mb-5">
          <div className="bg-gradient-to-br from-green-500/10 to-emerald-500/10 rounded-xl p-4 border border-green-500/10">
            <p className="text-xs text-white/40 mb-1"><CheckCircle className="w-3 h-3 inline mr-1" />本月完成</p>
            <p className="text-2xl font-bold text-green-400">{historyOrders.length}</p>
          </div>
          <div className="bg-gradient-to-br from-pink-500/10 to-purple-500/10 rounded-xl p-4 border border-pink-500/10">
            <p className="text-xs text-white/40 mb-1"><DollarSign className="w-3 h-3 inline mr-1" />本月收入</p>
            <p className="text-2xl font-bold text-pink-400">¥{monthIncome}</p>
          </div>
        </div>

        <div className="flex gap-2 mb-4">
          {['available', 'myorders', 'history'].map(k => (
            <button key={k} onClick={() => setTab(k as typeof tab)}
              className={'px-4 py-2 rounded-lg text-sm font-medium transition-all ' +
                (tab === k ? 'bg-pink-500 text-white shadow-lg' : 'bg-white/10 text-white/60 hover:text-white')}>
              {{available: '可接订单', myorders: '我的订单', history: '历史记录'}[k]}
              {k === 'available' && <span className="ml-1.5 px-1.5 py-0.5 bg-white/20 text-xs rounded-full">{available.length}</span>}
            </button>
          ))}
        </div>

        <div className="space-y-3">
          {tab === 'available' && (available.length ? available.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <p className="font-medium text-sm">{o.client} - {o.vtype}</p>
                  <p className="text-xs text-white/40 mt-0.5">{o.id}</p>
                </div>
                <span className="text-pink-300 font-bold text-sm">¥{o.price}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-xs text-white/40"><Clock className="w-3 h-3 inline mr-1" />{o.deadline}</span>
                <button onClick={() => setConfirmId(o.id)} className="px-4 py-1.5 bg-pink-500 rounded-lg text-xs hover:bg-pink-600">接单</button>
              </div>
            </div>
          )) : (
            <div className="text-center py-12 text-white/30">
              <Package className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p className="text-sm">暂无可接订单</p>
            </div>
          ))}

          {tab === 'myorders' && (myOrders.length ? myOrders.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5">
              <div className="flex justify-between items-start mb-2">
                <div><p className="font-medium text-sm">{o.client} - {o.vtype}</p><p className="text-xs text-white/40 mt-0.5">{o.id}</p></div>
                <span className={'px-2 py-0.5 rounded text-xs ' + (o.status === '制作中' ? 'bg-blue-500/20 text-blue-300' : 'bg-purple-500/20 text-purple-300')}>{o.status}</span>
              </div>
              <div className="flex justify-between"><span className="text-xs text-white/40">{o.deadline}</span><span className="text-pink-300 font-medium text-sm">¥{o.price}</span></div>
            </div>
          )) : (
            <div className="text-center py-12 text-white/30"><TrendingUp className="w-10 h-10 mx-auto mb-2 opacity-50" /><p className="text-sm">暂无进行中的订单</p></div>
          ))}

          {tab === 'history' && historyOrders.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5">
              <div className="flex justify-between items-start mb-2">
                <div><p className="font-medium text-sm">{o.client} - {o.vtype}</p><p className="text-xs text-white/40 mt-0.5">{o.id}</p></div>
                <span className="text-green-400 text-xs">{o.status}</span>
              </div>
              <div className="flex justify-between"><span className="text-xs text-white/40">{o.deadline}</span><span className="text-pink-300 font-medium text-sm">¥{o.price}</span></div>
            </div>
          ))}
        </div>
      </div>

      {confirmId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setConfirmId(null)}>
          <div className="bg-gray-900 rounded-2xl p-6 max-w-sm mx-4 border border-white/10" onClick={e => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-semibold">确认接单</h3>
              <button onClick={() => setConfirmId(null)}><X className="w-4 h-4 text-white/40" /></button>
            </div>
            <p className="text-sm text-white/60 mb-4">确认接受此订单？接单后需按时完成交付。</p>
            <button onClick={() => handleAccept(confirmId)} className="w-full py-2.5 bg-pink-500 rounded-xl text-sm font-medium hover:bg-pink-600">确定接单</button>
          </div>
        </div>
      )}

      {toast && (
        <div className="fixed bottom-6 right-4 z-50 px-4 py-3 rounded-xl border backdrop-blur-xl text-sm flex items-center gap-2 bg-green-500/20 border-green-500/30 text-green-300"
          style={{ animation: 'slideUp 0.3s ease-out' }}>
          <CheckCircle className="w-4 h-4" /><span>{toast.msg}</span>
        </div>
      )}
    </div>
  );
}
