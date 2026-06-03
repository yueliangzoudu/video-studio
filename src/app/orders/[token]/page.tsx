'use client';
import { useState } from 'react';
import { useParams } from 'next/navigation';
import { CheckCircle, AlertTriangle, MessageSquare, FileText, Download, Upload, Send, Clock, History } from 'lucide-react';

export default function OrderPage() {
  const { token } = useParams();
  const statuses = ['待接单', '制作中', '待审核', '已交付'];
  const [activeTab, setActiveTab] = useState(0);
  const [messages, setMessages] = useState([
    { role: 'system', text: '订单已创建，等待兼职接单...', time: '10:30' },
    { role: 'editor', text: '您好，我是您本次PPT的制作人员，需求已确认，开始制作', time: '10:45' },
    { role: 'customer', text: '收到，请尽快制作谢谢', time: '10:46' },
    { role: 'editor', text: '第一版初稿已完成，请查看附件', time: '11:30' },
  ]);
  const [msgInput, setMsgInput] = useState('');

  const handleSend = () => {
    if (!msgInput.trim()) return;
    setMessages(prev => [...prev, { role: 'customer', text: msgInput, time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }]);
    setMsgInput('');
    setTimeout(() => {
      setMessages(prev => [...prev, {
        role: 'editor', text: '收到! 已记录您的需求，修改完成后会通知您',
        time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      }]);
    }, 1200);
  };

  const tabs = [
    { icon: FileText, label: '订单信息' },
    { icon: MessageSquare, label: '留言沟通' },
    { icon: Download, label: '文件下载' },
  ];

  return (
    <div className="min-h-screen bg-black/40 text-white pb-20">
      <header className="bg-white/5 p-4 border-b border-white/10">
        <h1 className="text-xl font-bold">我的订单</h1>
        <span className="text-white/50 text-sm">ID: {(token as string)?.slice(0, 8)}...</span>
      </header>

      <div className="p-4 bg-white/5 border-b border-white/10">
        <CheckCircle className="w-8 h-8 text-green-400 mb-2" />
        <p className="text-lg font-medium">制作中</p>
        <p className="text-xs text-white/40 mt-1">预计完成: 2026-06-05 18:00</p>
        <div className="flex gap-2 mt-3">
          {statuses.map((s, i) => (
            <div key={i} className="flex-1 text-center">
              <div className={'h-2 rounded-full mb-1 ' + (i <= 1 ? 'bg-green-500' : i === 2 ? 'bg-gradient-to-r from-green-500 to-white/10' : 'bg-white/10')} />
              <span className={'text-xs ' + (i <= 1 ? 'text-green-400' : 'text-white/30')}>{s}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="p-4 border-b border-white/10">
        <h3 className="text-sm mb-3 text-white/50 flex items-center gap-1"><History className="w-3 h-3" /> 剩余修改次数</h3>
        <div className="grid grid-cols-2 gap-3 mb-3">
          <div className="bg-white/10 rounded-lg p-3 border border-white/5">
            <p className="text-white/50 text-xs">大改 (框架)</p>
            <p className="text-2xl font-bold text-pink-400">0/1</p>
          </div>
          <div className="bg-white/10 rounded-lg p-3 border border-white/5">
            <p className="text-white/50 text-xs">小改 (细节)</p>
            <p className="text-2xl font-bold text-cyan-400">1/2</p>
          </div>
        </div>
        <button className="w-full py-2 bg-gradient-to-r from-pink-500/20 to-purple-500/20 text-pink-300 rounded-lg text-sm border border-pink-500/20 hover:from-pink-500/30 hover:to-purple-500/30">
          申请修改
        </button>
      </div>

      <div className="flex border-b border-white/10 bg-white/5">
        {tabs.map((t, i) => (
          <button key={i} onClick={() => setActiveTab(i)}
            className={'flex-1 py-3 text-center text-sm flex items-center justify-center gap-1.5 transition-all ' +
              (i === activeTab ? 'text-pink-300 border-b-2 border-pink-500 bg-white/5' : 'text-white/50 hover:text-white/80')}>
            <t.icon className="w-4 h-4" /> {t.label}
          </button>
        ))}
      </div>

      <div className="overflow-y-auto" style={{ maxHeight: 'calc(100vh - 480px)' }}>
        {activeTab === 0 && (
          <div className="p-4 space-y-3 text-sm">
            <div className="bg-white/5 rounded-lg p-4 space-y-2">
              <div className="flex justify-between"><span className="text-white/40">PPT类型</span><span>毕业答辩</span></div>
              <div className="flex justify-between"><span className="text-white/40">页数</span><span>20页</span></div>
              <div className="flex justify-between"><span className="text-white/40">风格</span><span>商务简约</span></div>
              <div className="flex justify-between"><span className="text-white/40">截止时间</span><span>2026-06-05</span></div>
              <div className="flex justify-between"><span className="text-white/40">订单金额</span><span className="text-pink-300 font-bold">¥129</span></div>
              <div className="flex justify-between"><span className="text-white/40">支付状态</span><span className="text-green-400">已支付</span></div>
            </div>
          </div>
        )}

        {activeTab === 1 && (
          <div className="p-4">
            <div className="space-y-3 mb-4">
              {messages.map((m, i) => (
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
                placeholder="输入留言..."
                className="flex-1 bg-white/10 rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-pink-500/50" />
              <button onClick={handleSend} className="px-4 py-2.5 bg-pink-500 rounded-xl hover:bg-pink-600">
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {activeTab === 2 && (
          <div className="p-4 space-y-3">
            <div className="bg-white/5 rounded-lg p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <FileText className="w-8 h-8 text-pink-400" />
                <div><p className="text-sm font-medium">第一版初稿.pptx</p><p className="text-xs text-white/40">2.3 MB - 2026-06-03</p></div>
              </div>
              <button className="px-3 py-1.5 bg-pink-500/20 text-pink-300 rounded-lg text-sm flex items-center gap-1">
                <Download className="w-3 h-3" /> 下载
              </button>
            </div>
            <div className="border-2 border-dashed border-white/10 rounded-xl p-6 text-center">
              <Upload className="w-8 h-8 text-white/30 mx-auto mb-2" />
              <p className="text-sm text-white/40">点击上传参考资料</p>
              <p className="text-xs text-white/20 mt-1">支持 docx, pdf, ppt, 图片</p>
            </div>
          </div>
        )}
      </div>

      <div className="p-4 border-t border-white/10 bg-black/60 fixed bottom-0 w-full">
        <div className="flex gap-3 max-w-4xl mx-auto">
          <button className="flex-1 py-3 bg-gradient-to-r from-red-500/10 to-orange-500/10 text-red-300 rounded-xl text-sm border border-red-500/20 flex items-center justify-center gap-2 hover:from-red-500/20 hover:to-orange-500/20">
            <AlertTriangle className="w-4 h-4" /> 申请仲裁
          </button>
          <button className="flex-1 py-3 bg-gradient-to-r from-pink-500 to-purple-500 rounded-xl text-sm font-medium hover:opacity-90">
            确认收货
          </button>
        </div>
      </div>
    </div>
  );
}
