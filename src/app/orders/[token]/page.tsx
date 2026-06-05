'use client';
import { useState, useEffect, useRef } from 'react';
import { useParams } from 'next/navigation';
import { CheckCircle, AlertTriangle, MessageSquare, FileText, Download, Upload, Send, Clock, History, RefreshCw, FileVideo, Mic } from 'lucide-react';
import { getOrderById, getMessages, addMessage, updateOrder } from '@/lib/store';

const statusList = ['待接单', '制作中', '待审核', '已交付'];

export default function OrderPage() {
  const { token } = useParams();
  const order = getOrderById(token as string);
  const [activeTab, setActiveTab] = useState(0);
  const [chatMessages, setChatMessages] = useState(getMessages(token as string));
  const [msgInput, setMsgInput] = useState('');
  const [statusIdx, setStatusIdx] = useState(order?.status ?? 0);
  const [majorUsed, setMajorUsed] = useState(order?.majorUsed ?? 0);
  const [minorUsed, setMinorUsed] = useState(order?.minorUsed ?? 0);
  const [showDispute, setShowDispute] = useState(false);
  const [disputeReason, setDisputeReason] = useState('');
  const [showConfirm, setShowConfirm] = useState(false);
  // voice recognition
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null as any);
  const toggleListening = () => {
    if (isListening) {
      if (recognitionRef.current) recognitionRef.current.stop();
      setIsListening(false);
      return;
    }
    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SR) {
      alert('Browser does not support speech recognition');
      return;
    }
    const rec = new SR();
    rec.lang = "zh-CN";
    rec.continuous = false;
    rec.onresult = (e: any) => {
      setMsgInput(p => p + e.results[0][0].transcript);
      setIsListening(false);
    };
    rec.onend = () => setIsListening(false);
    rec.start();
    recognitionRef.current = rec;
    setIsListening(true);
  };


  const majorLimit = order?.majorLimit ?? 1;
  const minorLimit = order?.minorLimit ?? 2;

  // Listen for status updates from other tabs
  useEffect(() => {
    const interval = setInterval(() => {
      const updated = getOrderById(token as string);
      if (updated) {
        setStatusIdx(updated.status);
        setMajorUsed(updated.majorUsed);
        setMinorUsed(updated.minorUsed);
      }
    }, 2000);
    return () => clearInterval(interval);
  }, [token]);

  const handleSend = () => {
    if (!msgInput.trim()) return;
    addMessage({ orderId: token as string, role: 'customer', text: msgInput });
    setChatMessages(getMessages(token as string));
    setMsgInput('');
    setTimeout(() => {
      addMessage({ orderId: token as string, role: 'editor', text: '收到！已记录您的需求，修改完成后会通知您' });
      setChatMessages(getMessages(token as string));
    }, 1200);
  };

  const handleDispute = () => {
    if (!disputeReason.trim()) return;
    updateOrder(token as string, { disputed: true, disputeReason, disputeStatus: 'pending' });
    addMessage({ orderId: token as string, role: 'system', text: '已提交仲裁申请，管理员正在处理中' });
    setChatMessages(getMessages(token as string));
    setShowDispute(false);
    setDisputeReason('');
  };

  const handleConfirmDelivery = () => {
    updateOrder(token as string, { status: 3 });
    setStatusIdx(3);
    addMessage({ orderId: token as string, role: 'system', text: '客户已确认收货，订单完成' });
    setChatMessages(getMessages(token as string));
    setShowConfirm(false);
  };

  // If order not found, try to find by partial match for demo
  const displayOrder = order || {
    id: token as string,
    client: '演示客户',
    vtype: '短视频',
    duration: '3分钟',
    style: '生活记录',
    deadline: '2026-06-05',
    price: 79,
    status: statusIdx,
    needBGM: true,
    needSubtitles: false,
    description: '演示订单',
    createdAt: '2026-06-03',
    majorUsed, majorLimit: 1, minorUsed, minorLimit: 2, disputed: false,
  };

  const tabs = [
    { icon: FileText, label: '订单信息' },
    { icon: MessageSquare, label: '留言沟通' },
    { icon: Download, label: '文件下载' },
  ];

  return (
    <div className="min-h-screen bg-black/40 text-white pb-24">
      <header className="bg-white/5 p-4 border-b border-white/10">
        <h1 className="text-xl font-bold">我的订单</h1>
        <span className="text-white/50 text-sm">{displayOrder.id} - {displayOrder.client}</span>
      </header>

      {/* Status bar */}
      <div className="p-4 bg-white/5 border-b border-white/10">
        <div className="flex items-center gap-3 mb-2">
          <FileVideo className={'w-6 h-6 ' + (statusIdx >= 3 ? 'text-green-400' : 'text-pink-400')} />
          <p className="text-lg font-medium">{statusList[statusIdx]}</p>
        </div>
        <p className="text-xs text-white/40 mt-1">预计完成: {displayOrder.deadline}</p>
        <div className="flex gap-2 mt-3">
          {statusList.map((s, i) => (
            <div key={i} className="flex-1 text-center">
              <div className={'h-2 rounded-full mb-1 transition-all ' + (
                i < statusIdx ? 'bg-green-500' :
                i === statusIdx ? 'bg-pink-500' :
                i === statusIdx + 1 && statusIdx < 3 ? 'bg-gradient-to-r from-pink-500/50 to-white/10' :
                'bg-white/10'
              )} />
              <span className={'text-xs ' + (i <= statusIdx ? 'text-green-400' : i === statusIdx ? 'text-pink-300' : 'text-white/30')}>{s}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Revision counters */}
      <div className="p-4 border-b border-white/10">
        <h3 className="text-sm mb-3 text-white/50 flex items-center gap-1"><RefreshCw className="w-3 h-3" /> 免费修改次数</h3>
        <div className="grid grid-cols-2 gap-3 mb-3">
          <div className="bg-white/10 rounded-lg p-3 border border-white/5">
            <p className="text-white/50 text-xs">大改 (框架)</p>
            <p className="text-2xl font-bold text-pink-400">{majorUsed}/{majorLimit}</p>
          </div>
          <div className="bg-white/10 rounded-lg p-3 border border-white/5">
            <p className="text-white/50 text-xs">小改 (细节)</p>
            <p className="text-2xl font-bold text-cyan-400">{minorUsed}/{minorLimit}</p>
          </div>
        </div>
        <button onClick={() => {
          if (minorUsed < minorLimit) {
            updateOrder(token as string, { minorUsed: minorUsed + 1 });
            setMinorUsed(prev => prev + 1);
            addMessage({ orderId: token as string, role: 'system', text: '客户提交了小改申请 (剩余' + (minorLimit - minorUsed - 1) + '次)' });
            setChatMessages(getMessages(token as string));
          } else if (majorUsed < majorLimit) {
            updateOrder(token as string, { majorUsed: majorUsed + 1 });
            setMajorUsed(prev => prev + 1);
            addMessage({ orderId: token as string, role: 'system', text: '客户提交了大改申请 (剩余' + (majorLimit - majorUsed - 1) + '次)' });
            setChatMessages(getMessages(token as string));
          }
        }} className="w-full py-2 bg-gradient-to-r from-pink-500/20 to-purple-500/20 text-pink-300 rounded-lg text-sm border border-pink-500/20 hover:from-pink-500/30 hover:to-purple-500/30 disabled:opacity-30"
        disabled={minorUsed >= minorLimit && majorUsed >= majorLimit}>
          申请修改
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-white/10 bg-white/5">
        {tabs.map((t, i) => (
          <button key={i} onClick={() => setActiveTab(i)}
            className={'flex-1 py-3 text-center text-sm flex items-center justify-center gap-1.5 transition-all ' +
              (i === activeTab ? 'text-pink-300 border-b-2 border-pink-500 bg-white/5' : 'text-white/50 hover:text-white/80')}>
            <t.icon className="w-4 h-4" /> {t.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="overflow-y-auto" style={{ maxHeight: 'calc(100vh - 500px)' }}>
        {activeTab === 0 && (
          <div className="p-4 space-y-3 text-sm">
            <div className="bg-white/5 rounded-lg p-4 space-y-2">
              <div className="flex justify-between"><span className="text-white/40">视频类型</span><span>{displayOrder.vtype}</span></div>
              <div className="flex justify-between"><span className="text-white/40">时长</span><span>{displayOrder.duration}</span></div>
              <div className="flex justify-between"><span className="text-white/40">风格</span><span>{displayOrder.style}</span></div>
              <div className="flex justify-between"><span className="text-white/40">背景音乐</span><span>{displayOrder.needBGM ? '需要' : '不需要'}</span></div>
              <div className="flex justify-between"><span className="text-white/40">字幕</span><span>{displayOrder.needSubtitles ? '需要' : '不需要'}</span></div>
              <div className="flex justify-between"><span className="text-white/40">截止时间</span><span>{displayOrder.deadline}</span></div>
              <div className="flex justify-between"><span className="text-white/40">订单金额</span><span className="text-pink-300 font-bold">¥{displayOrder.price}</span></div>
              <div className="flex justify-between"><span className="text-white/40">支付状态</span><span className="text-green-400">已支付</span></div>
              {displayOrder.disputed && (
                <div className="flex justify-between"><span className="text-red-400">仲裁状态</span><span className="text-orange-300">{displayOrder.disputeStatus === 'pending' ? '处理中' : '已处理'}</span></div>
              )}
            </div>
            {displayOrder.description && (
              <div className="bg-white/5 rounded-lg p-4">
                <p className="text-xs text-white/40 mb-1">需求描述</p>
                <p className="text-sm">{displayOrder.description}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 1 && (
          <div className="p-4">
            <div className="space-y-3 mb-4 max-h-[400px] overflow-y-auto">
              {chatMessages.map((m, i) => (
                <div key={i} className={'flex ' + (m.role === 'customer' ? 'justify-end' : m.role === 'system' ? 'justify-center' : 'justify-start')}>
                  {m.role === 'system' ? (
                    <span className="text-xs text-white/30 bg-white/5 px-3 py-1 rounded-full">{m.text}</span>
                  ) : (
                    <div className={'max-w-[75%] rounded-2xl px-4 py-2.5 ' +
                      (m.role === 'customer' ? 'bg-pink-500/30 rounded-br-sm' : 'bg-white/10 rounded-bl-sm')}>
                      <p className="text-sm">{m.text}</p>
                      <p className="text-xs text-white/30 mt-1 text-right">{m.time}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
            <div className="flex gap-2">
              <input value={msgInput} onChange={e => setMsgInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleSend()}
                placeholder={isListening ? "正在听..." : "输入留言..."} disabled={statusIdx >= 3}
                className="flex-1 bg-white/10 rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-pink-500/50 disabled:opacity-30" />
              <button onClick={handleSend} disabled={statusIdx >= 3 || !msgInput.trim()}
                className="px-4 py-2.5 bg-pink-500 rounded-xl hover:bg-pink-600 disabled:opacity-30">
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {activeTab === 2 && (
          <div className="p-4 space-y-3">
            {displayOrder.deliveredFile && statusIdx >= 3 ? (
              <div className="bg-white/5 rounded-lg p-4 flex items-center justify-between border border-green-500/20">
                <div className="flex items-center gap-3">
                  <FileVideo className="w-8 h-8 text-green-400" />
                  <div>
                    <p className="text-sm font-medium">{displayOrder.deliveredFile}</p>
                    <p className="text-xs text-white/40">交付时间: {displayOrder.deliveredAt}</p>
                  </div>
                </div>
                <button className="px-3 py-1.5 bg-green-500/20 text-green-300 rounded-lg text-sm flex items-center gap-1 hover:bg-green-500/30">
                  <Download className="w-3 h-3" /> 下载
                </button>
              </div>
            ) : statusIdx >= 2 ? (
              <div className="bg-white/5 rounded-lg p-4 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <FileVideo className="w-8 h-8 text-pink-400" />
                  <div>
                    <p className="text-sm font-medium">初稿_v1.mp4</p>
                    <p className="text-xs text-white/40">待审核 - 5.2 MB</p>
                  </div>
                </div>
                <button className="px-3 py-1.5 bg-pink-500/20 text-pink-300 rounded-lg text-sm flex items-center gap-1 hover:bg-pink-500/30">
                  <Download className="w-3 h-3" /> 预览
                </button>
              </div>
            ) : (
              <div className="text-center py-12 text-white/20">
                <FileVideo className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p className="text-sm">暂无交付文件</p>
                <p className="text-xs mt-1">制作完成后将在此处显示</p>
              </div>
            )}
            <div className="border-2 border-dashed border-white/10 rounded-xl p-6 text-center hover:border-white/20 transition-all cursor-pointer"
              onClick={() => document.getElementById('client-file-upload')?.click()}>
              <Upload className="w-8 h-8 text-white/30 mx-auto mb-2" />
              <p className="text-sm text-white/40">点击上传参考资料</p>
              <p className="text-xs text-white/20 mt-1">支持 mp4, avi, 图片, docx</p>
              <input id="client-file-upload" type="file" className="hidden" />
            </div>
          </div>
        )}
      </div>

      {/* Bottom action buttons */}
      <div className="p-4 border-t border-white/10 bg-black/60 fixed bottom-0 w-full">
        <div className="flex gap-3 max-w-4xl mx-auto">
          {!displayOrder.disputed && (
            <button onClick={() => setShowDispute(true)}
              className="flex-1 py-3 bg-gradient-to-r from-red-500/10 to-orange-500/10 text-red-300 rounded-xl text-sm border border-red-500/20 flex items-center justify-center gap-2 hover:from-red-500/20 hover:to-orange-500/20">
              <AlertTriangle className="w-4 h-4" /> 申请仲裁
            </button>
          )}
          {statusIdx >= 2 && statusIdx < 3 && (
            <button onClick={() => setShowConfirm(true)}
              className="flex-1 py-3 bg-gradient-to-r from-pink-500 to-purple-500 rounded-xl text-sm font-medium hover:opacity-90">
              确认收货
            </button>
          )}
          {statusIdx >= 3 && (
            <div className="flex-1 py-3 bg-green-500/10 text-green-300 rounded-xl text-sm flex items-center justify-center gap-2">
              <CheckCircle className="w-4 h-4" /> 已交付完成
            </div>
          )}
        </div>
      </div>

      {/* Dispute modal */}
      {showDispute && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setShowDispute(false)}>
          <div className="bg-gray-900 rounded-2xl p-6 max-w-sm mx-4 border border-white/10" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold mb-2 flex items-center gap-2"><AlertTriangle className="w-4 h-4 text-orange-400" /> 申请仲裁</h3>
            <p className="text-sm text-white/60 mb-3">请描述您遇到的问题，管理员将介入处理</p>
            <textarea value={disputeReason} onChange={e => setDisputeReason(e.target.value)}
              rows={3} placeholder="请详细描述问题..." className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none resize-none mb-3" />
            <div className="flex gap-2">
              <button onClick={() => setShowDispute(false)} className="flex-1 py-2.5 bg-white/10 rounded-xl text-sm">取消</button>
              <button onClick={handleDispute} disabled={!disputeReason.trim()}
                className="flex-1 py-2.5 bg-orange-500 rounded-xl text-sm font-medium disabled:opacity-30">提交仲裁</button>
            </div>
          </div>
        </div>
      )}

      {/* Confirm delivery modal */}
      {showConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setShowConfirm(false)}>
          <div className="bg-gray-900 rounded-2xl p-6 max-w-sm mx-4 border border-white/10" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold mb-2 flex items-center gap-2"><CheckCircle className="w-4 h-4 text-green-400" /> 确认收货</h3>
            <p className="text-sm text-white/60 mb-4">确认已收到满意的交付成果？确认后订单将标记为已完成。</p>
            <div className="flex gap-2">
              <button onClick={() => setShowConfirm(false)} className="flex-1 py-2.5 bg-white/10 rounded-xl text-sm">取消</button>
              <button onClick={handleConfirmDelivery} className="flex-1 py-2.5 bg-green-500 rounded-xl text-sm font-medium">确认收货</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
