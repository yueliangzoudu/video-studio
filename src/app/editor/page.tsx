'use client';
import { useState, useCallback, useEffect, useRef } from 'react';
import { Package, TrendingUp, DollarSign, CheckCircle, Clock, Award, X, Upload, MessageSquare, Mic } from 'lucide-react';
import { getPendingOrders, getOrders, updateOrder, addMessage, getMessages, getEditors } from '@/lib/store';

export default function EditorPage() {
  const [tab, setTab] = useState<'available' | 'myorders' | 'history'>('available');
  const [available, setAvailable] = useState(getPendingOrders());
  const [myOrders, setMyOrders] = useState(getOrders().filter(o => o.status === 1 || o.status === 2));
  const [historyOrders, setHistoryOrders] = useState(getOrders().filter(o => o.status === 3));
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [uploadId, setUploadId] = useState<string | null>(null);
  const [chatId, setChatId] = useState<string | null>(null);
  const [chatInput, setChatInput] = useState('');
  const [chatMessages, setChatMessages] = useState<any[]>([]);  const [editorIsListening, setEditorIsListening] = useState(false);  const editorRecognitionRef = useRef(null as any);  const editorToggleListening = () => {
    if (editorIsListening) {
      if (editorRecognitionRef.current) editorRecognitionRef.current.stop();
      setEditorIsListening(false);
      return;
    }
    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SR) { alert('Browser does not support speech recognition'); return; }
    const rec = new SR();
    rec.lang = 'zh-CN';
    rec.continuous = false;
    rec.onresult = (e: any) => { setChatInput(p => p + e.results[0][0].transcript); setEditorIsListening(false); };
    rec.onend = () => setEditorIsListening(false);
    rec.start();
    editorRecognitionRef.current = rec;
    setEditorIsListening(true);
  };
  const [toast, setToast] = useState<{ msg: string; type?: string } | null>(null);

  const showToast = useCallback((msg: string, type?: string) => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 2500);
  }, []);

  // Refresh data periodically
  useEffect(() => {
    const interval = setInterval(() => {
      setAvailable(getPendingOrders());
      setMyOrders(getOrders().filter(o => o.status === 1 || o.status === 2));
      setHistoryOrders(getOrders().filter(o => o.status === 3));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleAccept = (id: string) => {
    updateOrder(id, { status: 1 });
    addMessage({ orderId: id, role: 'system', text: '兼职已接单，开始制作' });
    setAvailable(getPendingOrders());
    setMyOrders(getOrders().filter(o => o.status === 1 || o.status === 2));
    setConfirmId(null);
    showToast('接单成功！开始制作吧', 'success');
  };

  const handleUpload = (id: string) => {
    updateOrder(id, { status: 2, deliveredFile: '成品_v1.mp4', deliveredAt: new Date().toLocaleDateString('zh-CN') });
    addMessage({ orderId: id, role: 'system', text: '兼职已上传成品，等待客户审核' });
    setMyOrders(getOrders().filter(o => o.status === 1 || o.status === 2));
    setUploadId(null);
    showToast('上传成功！等待客户审核', 'success');
  };

  const openChat = (id: string) => {
    setChatId(id);
    setChatMessages(getMessages(id));
    setChatInput('');
  };

  const sendChat = () => {
    if (!chatInput.trim() || !chatId) return;
    addMessage({ orderId: chatId, role: 'editor', text: chatInput });
    setChatMessages(getMessages(chatId));
    setChatInput('');
  };

  const monthIncome = historyOrders.reduce((s, o) => s + o.price, 0);

  const statusColors: Record<string, string> = { '1': 'bg-blue-500/20 text-blue-300', '2': 'bg-purple-500/20 text-purple-300' };

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-3xl mx-auto p-4 md:p-6">
        <h1 className="text-xl font-bold mb-5 flex items-center gap-2">
          <Award className="w-5 h-5 text-pink-400" /> 兼职工作台
        </h1>

        <div className="grid grid-cols-2 gap-3 mb-5">
          <div className="bg-gradient-to-br from-green-500/10 to-emerald-500/10 rounded-xl p-4 border border-green-500/10">
            <p className="text-xs text-white/40 mb-1"><CheckCircle className="w-3 h-3 inline mr-1" /> 本月完成</p>
            <p className="text-2xl font-bold text-green-400">{historyOrders.length}</p>
          </div>
          <div className="bg-gradient-to-br from-pink-500/10 to-purple-500/10 rounded-xl p-4 border border-pink-500/10">
            <p className="text-xs text-white/40 mb-1"><DollarSign className="w-3 h-3 inline mr-1" /> 本月收入</p>
            <p className="text-2xl font-bold text-pink-400">¥{monthIncome}</p>
          </div>
        </div>

        <div className="flex gap-2 mb-4">
          {(['available', 'myorders', 'history'] as const).map(k => (
            <button key={k} onClick={() => setTab(k)}
              className={'px-4 py-2 rounded-lg text-sm font-medium transition-all ' +
                (tab === k ? 'bg-pink-500 text-white shadow-lg' : 'bg-white/10 text-white/60 hover:text-white')}>
              {{available: '可接订单', myorders: '进行中', history: '已完成'}[k]}
              {k === 'available' && available.length > 0 && <span className="ml-1.5 px-1.5 py-0.5 bg-white/20 text-xs rounded-full">{available.length}</span>}
            </button>
          ))}
        </div>

        <div className="space-y-3">
          {tab === 'available' && (available.length ? available.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5 hover:border-pink-500/20 transition-all">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <p className="font-medium text-sm">{o.client} - {o.vtype} ({o.duration})</p>
                  <p className="text-xs text-white/40 mt-0.5">{o.id} · {o.style}</p>
                </div>
                <span className="text-pink-300 font-bold text-sm">¥{o.price}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-xs text-white/40"><Clock className="w-3 h-3 inline mr-1" />{o.deadline}</span>
                <button onClick={() => setConfirmId(o.id)} className="px-4 py-1.5 bg-pink-500 rounded-lg text-xs hover:bg-pink-600 transition-all">接单</button>
              </div>
            </div>
          )) : (
            <div className="text-center py-12 text-white/30">
              <Package className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p className="text-sm">暂无可接订单</p>
              <p className="text-xs text-white/20 mt-1">有新订单时会自动出现</p>
            </div>
          ))}

          {tab === 'myorders' && (myOrders.length ? myOrders.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5 hover:border-pink-500/20 transition-all">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <p className="font-medium text-sm">{o.client} - {o.vtype}</p>
                  <p className="text-xs text-white/40 mt-0.5">{o.id}</p>
                </div>
                <span className={'px-2 py-0.5 rounded text-xs ' + (statusColors[String(o.status)] || 'bg-white/10')}>
                  {o.status === 1 ? '制作中' : '待审核'}
                </span>
              </div>
              <p className="text-xs text-white/30 mb-2 truncate">{o.description}</p>
              <div className="flex justify-between items-center">
                <div className="flex gap-1">
                  <button onClick={() => openChat(o.id)} className="px-2.5 py-1 bg-white/10 rounded text-xs hover:bg-white/20"><MessageSquare className="w-3 h-3 inline mr-1" />留言</button>
                  {o.status === 1 && <button onClick={() => setUploadId(o.id)} className="px-2.5 py-1 bg-green-500/20 text-green-300 rounded text-xs hover:bg-green-500/30"><Upload className="w-3 h-3 inline mr-1" />上传</button>}
                </div>
                <span className="text-pink-300 font-medium text-sm">¥{o.price}</span>
              </div>
            </div>
          )) : (
            <div className="text-center py-12 text-white/30">
              <TrendingUp className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p className="text-sm">暂无进行中的订单</p>
            </div>
          ))}

          {tab === 'history' && (historyOrders.length ? historyOrders.map(o => (
            <div key={o.id} className="bg-white/10 rounded-xl p-4 backdrop-blur-sm border border-white/5">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <p className="font-medium text-sm">{o.client} - {o.vtype}</p>
                  <p className="text-xs text-white/40 mt-0.5">{o.id}</p>
                </div>
                <span className="text-green-400 text-xs px-2 py-0.5 bg-green-500/10 rounded">已交付</span>
              </div>
              <div className="flex justify-between">
                <span className="text-xs text-white/40">{o.deadline}</span>
                <span className="text-pink-300 font-medium text-sm">¥{o.price}</span>
              </div>
            </div>
          )) : (
            <div className="text-center py-12 text-white/30">
              <Award className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p className="text-sm">暂无已完成订单</p>
            </div>
          ))}
        </div>
      </div>

      {/* Accept confirm modal */}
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

      {/* Upload modal */}
      {uploadId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setUploadId(null)}>
          <div className="bg-gray-900 rounded-2xl p-6 max-w-sm mx-4 border border-white/10" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold mb-3">上传成品</h3>
            <p className="text-sm text-white/60 mb-4">确认上传成品视频？上传后将进入客户审核阶段。</p>
            <button onClick={() => handleUpload(uploadId)} className="w-full py-2.5 bg-green-500 rounded-xl text-sm font-medium hover:bg-green-600 mb-2">确认上传</button>
            <button onClick={() => setUploadId(null)} className="w-full py-2 bg-white/10 rounded-xl text-sm">取消</button>
          </div>
        </div>
      )}

      {/* Chat modal */}
      {chatId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setChatId(null)}>
          <div className="bg-gray-900 rounded-2xl p-4 max-w-sm w-full mx-4 border border-white/10 max-h-[80vh] flex flex-col" onClick={e => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-3">
              <h3 className="font-semibold text-sm">留言沟通</h3>
              <button onClick={() => setChatId(null)}><X className="w-4 h-4 text-white/40" /></button>
            </div>
            <div className="flex-1 space-y-3 mb-3 max-h-[300px] overflow-y-auto">
              {chatMessages.map((m: any, i: number) => (
                <div key={i} className={'flex ' + (m.role === 'editor' ? 'justify-end' : m.role === 'system' ? 'justify-center' : 'justify-start')}>
                  {m.role === 'system' ? (
                    <span className="text-xs text-white/30 bg-white/5 px-3 py-1 rounded-full">{m.text}</span>
                  ) : (
                    <div className={'max-w-[80%] rounded-2xl px-3 py-2 text-xs ' + (m.role === 'editor' ? 'bg-pink-500/30 rounded-br-sm' : 'bg-white/10 rounded-bl-sm')}>
                      <p>{m.text}</p>
                      <p className="text-[10px] text-white/30 mt-0.5 text-right">{m.time}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
            <div className="flex gap-2">
              <input value={chatInput} onChange={e => setChatInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && sendChat()}
                placeholder={editorIsListening ? "正在听..." : "输入回复..."} className="flex-1 bg-white/10 rounded-lg px-3 py-2 text-xs outline-none" />
              <button onClick={editorToggleListening}
                className={"px-2 py-2 rounded-lg hover:bg-white/10 transition-all " + (editorIsListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")}>
                <Mic className={"w-3 h-3 " + (editorIsListening ? "text-red-400 animate-pulse" : "text-white/60")} />
              </button>
              <button onClick={sendChat} className="px-3 py-2 bg-pink-500 rounded-lg"><MessageSquare className="w-3 h-3" /></button>
            </div>
          </div>
        </div>
      )}

      {/* Toast */}
      {toast && (
        <div className={'fixed bottom-6 right-4 z-50 px-4 py-3 rounded-xl border backdrop-blur-xl text-sm flex items-center gap-2 ' +
          (toast.type === 'success' ? 'bg-green-500/20 border-green-500/30 text-green-300' : 'bg-blue-500/20 border-blue-500/30 text-blue-300')}
          style={{ animation: 'slideUp 0.3s ease-out' }}>
          <CheckCircle className="w-4 h-4" /><span>{toast.msg}</span>
        </div>
      )}
    </div>
  );
}
