'use client';
import { useState, useCallback, useEffect, useRef } from 'react';
import { Bot, Calculator, Send, CheckCircle, Sparkles, MessageSquare } from 'lucide-react';
import { useToast } from '@/components/Toast';

const priceRules: Record<string, { base: number; extras: Record<string, number> }> = {
  '短视频': { base: 59, extras: { '1分钟': -10, '3分钟': 0, '5分钟': 20, '10分钟+': 50 } },
  '婚礼视频': { base: 199, extras: { '1分钟': -30, '3分钟': 0, '5分钟': 50, '10分钟+': 100 } },
  '宣传片': { base: 149, extras: { '1分钟': -20, '3分钟': 0, '5分钟': 40, '10分钟+': 80 } },
  '产品展示': { base: 99, extras: { '1分钟': -10, '3分钟': 0, '5分钟': 30, '10分钟+': 60 } },
  '其他': { base: 79, extras: { '1分钟': -10, '3分钟': 0, '5分钟': 20, '10分钟+': 50 } },
};

function calcPrice(videoType: string, duration: string, needBGM: boolean, needSubtitles: boolean, deadline: string): number {
  const rule = priceRules[videoType] || priceRules['其他'];
  const durFee = rule.extras[duration] || 0;
  let total = rule.base + durFee;
  if (needBGM) total += 20;
  if (needSubtitles) total += 30;
  if (deadline === '24h') total += 40;
  if (deadline === '48h') total += 20;
  return total;
}

interface FormData {
  videoType: string; duration: string; style: string; deadline: string; needBGM: boolean; needSubtitles: boolean; description: string;
}

export default function AICustomerServicePage() {
  const { addToast } = useToast();
  const [step, setStep] = useState<'chat' | 'form' | 'quote' | 'done'>('chat');
  const [form, setForm] = useState<FormData>({ videoType: '', duration: '3分钟', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '' });
  const [messages, setMessages] = useState<{ role: string; text: string }[]>([
    { role: 'bot', text: '你好! 我是AI客服小助手，请问你需要做什么类型的视频呢？' }
  ]);
  const [inputVal, setInputVal] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, isTyping]);

  const addBotMessage = useCallback((text: string) => {
    setIsTyping(true);
    let idx = 0;
    setMessages(prev => [...prev, { role: 'bot_typing', text: '' }]);
    const interval = setInterval(() => {
      idx++;
      setMessages(prev => {
        const newMsgs = [...prev];
        newMsgs[newMsgs.length - 1] = { role: 'bot', text: text.slice(0, idx) };
        return newMsgs;
      });
      if (idx >= text.length) { clearInterval(interval); setIsTyping(false); }
    }, 25);
  }, []);

  const handleChatSend = () => {
    if (!inputVal.trim() || isTyping) return;
    setMessages(prev => [...prev, { role: 'user', text: inputVal }]);
    const userText = inputVal;
    setInputVal('');
    setTimeout(() => {
      if (userText.includes('视频') || userText.includes('剪辑') || userText.includes('制作') || userText.includes('做')) {
        addBotMessage('好的! 我来帮你收集一下需求信息，填写下方表单后我可以自动报价哦~');
        setTimeout(() => setStep('form'), 800);
      } else {
        addBotMessage('我是视频剪辑AI客服，请问你需要制作视频吗？输入"视频"或"剪辑"开始~');
      }
    }, 500);
  };

  const totalPrice = calcPrice(form.videoType, form.duration, form.needBGM, form.needSubtitles, form.deadline);
  const baseRule = priceRules[form.videoType] || priceRules['其他'];

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-4xl mx-auto p-4 md:p-6">
        <div className="flex items-center gap-3 mb-6">
          <Bot className="w-8 h-8 text-pink-400" />
          <h1 className="text-2xl font-bold">AI 智能客服</h1>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
          <div className="md:col-span-3 space-y-4">
            <div className="bg-white/10 rounded-xl p-4 backdrop-blur-sm h-[400px] overflow-y-auto space-y-3">
              {messages.map((msg, i) => (
                <div key={i} className={'flex ' + (msg.role === 'user' ? 'justify-end' : 'justify-start')}>
                  <div className={'max-w-[80%] rounded-2xl px-4 py-3 text-sm ' + (msg.role === 'user' ? 'bg-pink-500/30 rounded-br-sm' : 'bg-white/10 rounded-bl-sm')}>
                    {msg.role === 'bot' && <Bot className="w-4 h-4 text-pink-300 inline mr-1" />}
                    {msg.text}
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start">
                  <div className="bg-white/10 rounded-2xl rounded-bl-sm px-4 py-3">
                    <span className="typing-dot" /><span className="typing-dot" /><span className="typing-dot" />
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {step === 'chat' && (
              <div className="flex gap-2">
                <input value={inputVal} onChange={e => setInputVal(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && handleChatSend()}
                  placeholder={isTyping ? 'AI正在输入...' : '输入你的需求...'}
                  disabled={isTyping}
                  className={'flex-1 bg-white/10 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-pink-500/50 ' + (isTyping ? 'opacity-50' : '')} />
                <button onClick={handleChatSend} disabled={isTyping}
                  className={'px-4 py-3 rounded-xl ' + (isTyping ? 'bg-white/10 text-white/30' : 'bg-pink-500 hover:bg-pink-600')}>
                  <Send className="w-4 h-4" />
                </button>
              </div>
            )}
          </div>

          <div className="md:col-span-2 space-y-4">
            {step === 'form' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <h3 className="font-semibold text-pink-300 flex items-center gap-2"><MessageSquare className="w-4 h-4" /> 需求采集</h3>
                <div>
                  <label className="text-xs text-white/50 block mb-1">视频类型</label>
                  <select value={form.videoType} onChange={e => setForm(p => ({ ...p, videoType: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="">请选择</option>
                    <option value="短视频">短视频</option>
                    <option value="婚礼视频">婚礼视频</option>
                    <option value="宣传片">宣传片</option>
                    <option value="产品展示">产品展示</option>
                    <option value="其他">其他</option>
                  </select>
                </div>
                <div>
                  <label className="text-xs text-white/50 block mb-1">时长</label>
                  <select value={form.duration} onChange={e => setForm(p => ({ ...p, duration: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="1分钟">1分钟</option>
                    <option value="3分钟">3分钟</option>
                    <option value="5分钟">5分钟</option>
                    <option value="10分钟+">10分钟以上</option>
                  </select>
                </div>
                <div>
                  <label className="text-xs text-white/50 block mb-1">风格要求</label>
                  <input value={form.style} onChange={e => setForm(p => ({ ...p, style: e.target.value }))}
                    placeholder="如：商务正式、温馨浪漫、科技感..."
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none" />
                </div>
                <div>
                  <label className="text-xs text-white/50 block mb-1">截止时间</label>
                  <select value={form.deadline} onChange={e => setForm(p => ({ ...p, deadline: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="">请选择</option>
                    <option value="24h">24小时内 (加急)</option>
                    <option value="48h">48小时内</option>
                    <option value="3d">3天内</option>
                    <option value="5d">5天内</option>
                    <option value="7d+">7天以上</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={form.needBGM} onChange={e => setForm(p => ({ ...p, needBGM: e.target.checked }))}
                      className="accent-pink-500" /> 需要背景音乐 (+20元)
                  </label>
                  <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={form.needSubtitles} onChange={e => setForm(p => ({ ...p, needSubtitles: e.target.checked }))}
                      className="accent-pink-500" /> 需要字幕 (+30元)
                  </label>
                </div>
                <div>
                  <label className="text-xs text-white/50 block mb-1">补充说明</label>
                  <textarea value={form.description} onChange={e => setForm(p => ({ ...p, description: e.target.value }))}
                    rows={2} placeholder="其他需求..." className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none resize-none" />
                </div>
                <button onClick={() => {
                  if (!form.videoType || !form.style || !form.deadline) return;
                  setStep('quote');
                  addToast('info', '报价已生成，请确认');
                }} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Calculator className="w-4 h-4 inline mr-2" />AI 自动报价
                </button>
              </div>
            )}

            {step === 'quote' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <h3 className="font-semibold text-green-300 flex items-center gap-2"><Calculator className="w-4 h-4" /> 自动报价</h3>
                <div className="bg-white/5 rounded-lg p-4 space-y-2 text-sm">
                  <div className="flex justify-between"><span className="text-white/50">{form.videoType} ({form.duration})</span><span>¥{baseRule.base}</span></div>
                  {form.needBGM && <div className="flex justify-between"><span className="text-white/50">背景音乐</span><span>+¥20</span></div>}
                  {form.needSubtitles && <div className="flex justify-between"><span className="text-white/50">字幕</span><span>+¥30</span></div>}
                  {(form.deadline === '24h') && <div className="flex justify-between"><span className="text-orange-300">加急(24h)</span><span className="text-orange-300">+¥40</span></div>}
                  {(form.deadline === '48h') && <div className="flex justify-between"><span className="text-orange-300">加急(48h)</span><span className="text-orange-300">+¥20</span></div>}
                  <div className="border-t border-white/10 pt-2 flex justify-between font-bold text-lg">
                    <span className="text-pink-300">最终报价</span>
                    <span className="text-pink-300">¥{totalPrice}</span>
                  </div>
                </div>
                <p className="text-xs text-white/30 text-center">* 报价仅供参考</p>
                <button onClick={() => { setStep('done'); addToast('success', '订单已创建，已进入后台待派单'); }}
                  className="w-full py-3 bg-green-500 rounded-xl hover:bg-green-600 text-sm font-medium">
                  <CheckCircle className="w-4 h-4 inline mr-2" /> 确认建单
                </button>
                <button onClick={() => {
                  setStep('chat');
                  setForm({ videoType: '', duration: '3分钟', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '' });
                  setMessages([{ role: 'bot', text: '你好! 我是AI客服小助手，请问你需要做什么类型的视频呢？' }]);
                }} className="w-full py-2 text-white/50 text-sm hover:text-white">重新采集</button>
              </div>
            )}

            {step === 'done' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <div className="text-center py-6">
                  <CheckCircle className="w-16 h-16 text-green-400 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-green-400">订单已创建!</h3>
                  <p className="text-white/50 text-sm mt-2">订单已自动进入后台待派单</p>
                </div>
                <div className="bg-white/5 rounded-lg p-4 space-y-2 text-sm">
                  <div className="flex justify-between"><span className="text-white/50">订单号</span><span>#VID-{Date.now().toString(36).toUpperCase()}</span></div>
                  <div className="flex justify-between"><span className="text-white/50">类型</span><span>{form.videoType} ({form.duration})</span></div>
                  <div className="flex justify-between"><span className="text-white/50">风格</span><span>{form.style}</span></div>
                  <div className="flex justify-between font-bold"><span className="text-pink-300">金额</span><span className="text-pink-300">¥{totalPrice}</span></div>
                </div>
                <button onClick={() => {
                  setStep('chat');
                  setForm({ videoType: '', duration: '3分钟', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '' });
                  setMessages([{ role: 'bot', text: '你好! 我是AI客服小助手，请问你需要做什么类型的视频呢？' }]);
                }} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Sparkles className="w-4 h-4 inline mr-2" /> 继续接单
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
