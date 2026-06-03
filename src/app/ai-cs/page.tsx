'use client';
import { useState } from 'react';
import { useToast } from '@/components/Toast';
import { Bot, Calculator, FileText, Send, CheckCircle, Sparkles, MessageSquare } from 'lucide-react';

const priceRules: Record<string, { base: number; extras: Record<string, number> }> = {
  '\u77ed\u89c6\u9891': { base: 59, extras: { '1\u5206\u949f': -10, '3\u5206\u949f': 0, '5\u5206\u949f': 20, '10\u5206\u949f+': 50 } },
  '\u5a5a\u793c\u89c6\u9891': { base: 199, extras: { '1\u5206\u949f': -30, '3\u5206\u949f': 0, '5\u5206\u949f': 50, '10\u5206\u949f+': 100 } },
  '\u5ba3\u4f20\u7247': { base: 149, extras: { '1\u5206\u949f': -20, '3\u5206\u949f': 0, '5\u5206\u949f': 40, '10\u5206\u949f+': 80 } },
  '\u4ea7\u54c1\u5c55\u793a': { base: 99, extras: { '1\u5206\u949f': -10, '3\u5206\u949f': 0, '5\u5206\u949f': 30, '10\u5206\u949f+': 60 } },
  '\u5176\u4ed6': { base: 79, extras: { '1\u5206\u949f': -10, '3\u5206\u949f': 0, '5\u5206\u949f': 20, '10\u5206\u949f+': 50 } },
};

function calcPrice(videoType: string, duration: string, needBGM: boolean, needSubtitles: boolean, deadline: string): number {
  const rule = priceRules[videoType] || priceRules['\u5176\u4ed6'];
  const durFee = rule.extras[duration] || 0;
  let total = rule.base + durFee;
  if (needBGM) total += 20;
  if (needSubtitles) total += 30;
  if (deadline === '24h') total += 40;
  if (deadline === '48h') total += 20;
  return total;
}

interface FormData {
  videoType: string;
  duration: string;
  style: string;
  deadline: string;
  needBGM: boolean;
  needSubtitles: boolean;
  description: string;
}

export default function AICustomerServicePage() {
  const { addToast } = useToast();
  const [step, setStep] = useState<'chat' | 'form' | 'quote' | 'done'>('chat');
  const [form, setForm] = useState<FormData>({
    videoType: '', duration: '3\u5206\u949f', style: '', deadline: '',
    needBGM: false, needSubtitles: false, description: '',
  });
  const [messages, setMessages] = useState([
    { role: 'bot', text: '\u4f60\u597d! \u6211\u662fAI\u5ba2\u670d\u5c0f\u52a9\u624b\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u505a\u4ec0\u4e48\u7c7b\u578b\u7684\u89c6\u9891\u5462\uff1f' },
  ]);
  const [inputVal, setInputVal] = useState('');

  const handleChatSend = () => {
    if (!inputVal.trim()) return;
    setMessages(prev => [...prev, { role: 'user', text: inputVal }]);
    const userText = inputVal;
    setInputVal('');
    setTimeout(() => {
      if (userText.includes('\u89c6\u9891') || userText.includes('\u526a\u8f91') || userText.includes('\u5236\u4f5c') || userText.includes('\u505a')) {
        setMessages(prev => [...prev, { role: 'bot', text: '\u597d\u7684! \u6211\u6765\u5e2e\u4f60\u6536\u96c6\u4e00\u4e0b\u9700\u6c42\u4fe1\u606f\uff0c\u586b\u5199\u4e0b\u65b9\u8868\u5355\u540e\u6211\u53ef\u4ee5\u81ea\u52a8\u62a5\u4ef7\u54e6~' }]);
        setStep('form');
      } else {
        setMessages(prev => [...prev, { role: 'bot', text: '\u6211\u662F\u89c6\u9891\u526a\u8f91AI\u5ba2\u670d\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u5236\u4f5c\u89c6\u9891\u5417\uff1f\u8f93\u5165\u201c\u89c6\u9891\u201d\u6216\u201c\u526a\u8f91\u201d\u5f00\u59cb~' }]);
      }
    }, 800);
  };

  const handleFormSubmit = () => {
    if (!form.videoType || !form.style || !form.deadline) return;
    setStep('quote');
    addToast('info', '\u62a5\u4ef7\u5df2\u751f\u6210\uff0c\u8bf7\u786e\u8ba4');
  };

  const handleConfirm = () => {
    setStep('done');
    addToast('success', '\u8ba2\u5355\u5df2\u521b\u5efa\uff0c\u5df2\u8fdb\u5165\u540e\u53f0\u5f85\u6d3e\u5355');
  };

  const handleReset = () => {
    setStep('chat');
    setForm({ videoType: '', duration: '3\u5206\u949f', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '' });
    setMessages([{ role: 'bot', text: '\u4f60\u597d! \u6211\u662FAI\u5ba2\u670d\u5c0f\u52a9\u624b\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u505a\u4ec0\u4e48\u7c7b\u578b\u7684\u89c6\u9891\u5462\uff1f' }]);
  };

  const totalPrice = calcPrice(form.videoType, form.duration, form.needBGM, form.needSubtitles, form.deadline);
  const baseRule = priceRules[form.videoType] || priceRules['\u5176\u4ed6'];

  return (
    <div className="min-h-screen bg-black/50 text-white">
      <div className="max-w-4xl mx-auto p-4 md:p-6">
        <div className="flex items-center gap-3 mb-6">
          <Bot className="w-8 h-8 text-pink-400" />
          <h1 className="text-2xl font-bold">AI \u667a\u80fd\u5ba2\u670d</h1>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
          <div className="md:col-span-3 space-y-4">
            <div className="bg-white/10 rounded-xl p-4 backdrop-blur-sm h-[400px] overflow-y-auto space-y-3">
              {messages.map((msg, i) => (
                <div key={i} className={'flex ' + (msg.role === 'user' ? 'justify-end' : 'justify-start')}>
                  <div className={'max-w-[80%] rounded-2xl px-4 py-3 text-sm ' + (msg.role === 'user'
                    ? 'bg-pink-500/30 rounded-br-sm' : 'bg-white/10 rounded-bl-sm')}>
                    {msg.role === 'bot' && <Bot className="w-4 h-4 text-pink-300 inline mr-1" />}
                    {msg.text}
                  </div>
                </div>
              ))}
            </div>

            {step === 'chat' && (
              <div className="flex gap-2">
                <input value={inputVal} onChange={e => setInputVal(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && handleChatSend()}
                  placeholder="\u8f93\u5165\u4f60\u7684\u9700\u6c42..."
                  className="flex-1 bg-white/10 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-pink-500/50" />
                <button onClick={handleChatSend} className="px-4 py-3 bg-pink-500 rounded-xl hover:bg-pink-600">
                  <Send className="w-4 h-4" />
                </button>
              </div>
            )}
          </div>

          <div className="md:col-span-2 space-y-4">
            {step === 'form' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <h3 className="font-semibold text-pink-300 flex items-center gap-2">
                  <MessageSquare className="w-4 h-4" /> \u9700\u6c42\u91c7\u96c6
                </h3>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u89c6\u9891\u7c7b\u578b</label>
                  <select value={form.videoType} onChange={e => setForm(p => ({ ...p, videoType: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="">\u8bf7\u9009\u62e9</option>
                    <option value="\u77ed\u89c6\u9891">\u77ed\u89c6\u9891</option>
                    <option value="\u5a5a\u793c\u89c6\u9891">\u5a5a\u793c\u89c6\u9891</option>
                    <option value="\u5ba3\u4f20\u7247">\u5ba3\u4f20\u7247</option>
                    <option value="\u4ea7\u54c1\u5c55\u793a">\u4ea7\u54c1\u5c55\u793a</option>
                    <option value="\u5176\u4ed6">\u5176\u4ed6</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u65f6\u957f</label>
                  <select value={form.duration} onChange={e => setForm(p => ({ ...p, duration: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="1\u5206\u949f">1\u5206\u949f</option>
                    <option value="3\u5206\u949f">3\u5206\u949f</option>
                    <option value="5\u5206\u949f">5\u5206\u949f</option>
                    <option value="10\u5206\u949f+">10\u5206\u949f\u4ee5\u4e0a</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u98ce\u683c\u8981\u6c42</label>
                  <input value={form.style} onChange={e => setForm(p => ({ ...p, style: e.target.value }))}
                    placeholder="\u5982\uff1a\u5546\u52a1\u6b63\u5f0f\u3001\u6e29\u99a8\u6d6a\u6f2b\u3001\u79d1\u6280\u611f..."
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none" />
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u622a\u6b62\u65f6\u95f4</label>
                  <select value={form.deadline} onChange={e => setForm(p => ({ ...p, deadline: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="">\u8bf7\u9009\u62e9</option>
                    <option value="24h">24\u5c0f\u65f6\u5185 (\u52a0\u6025)</option>
                    <option value="48h">48\u5c0f\u65f6\u5185</option>
                    <option value="3d">3\u5929\u5185</option>
                    <option value="5d">5\u5929\u5185</option>
                    <option value="7d+">7\u5929\u4ee5\u4e0a</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={form.needBGM} onChange={e => setForm(p => ({ ...p, needBGM: e.target.checked }))}
                      className="accent-pink-500" />
                    \u9700\u8981\u80cc\u666f\u97f3\u4e50 (+20\u5143)
                  </label>
                  <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={form.needSubtitles} onChange={e => setForm(p => ({ ...p, needSubtitles: e.target.checked }))}
                      className="accent-pink-500" />
                    \u9700\u8981\u5b57\u5e55 (+30\u5143)
                  </label>
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u8865\u5145\u8bf4\u660e</label>
                  <textarea value={form.description} onChange={e => setForm(p => ({ ...p, description: e.target.value }))}
                    rows={2} placeholder="\u5176\u4ed6\u9700\u6c42..."
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none resize-none" />
                </div>

                <button onClick={handleFormSubmit} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Calculator className="w-4 h-4 inline mr-2" />AI \u81ea\u52a8\u62a5\u4ef7
                </button>
              </div>
            )}

            {step === 'quote' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <h3 className="font-semibold text-green-300 flex items-center gap-2">
                  <Calculator className="w-4 h-4" /> \u81ea\u52a8\u62a5\u4ef7
                </h3>
                <div className="bg-white/5 rounded-lg p-4 space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-white/50">{form.videoType} ({form.duration})</span>
                    <span>\u00a5{baseRule.base}</span>
                  </div>
                  {form.needBGM && <div className="flex justify-between"><span className="text-white/50">\u80cc\u666f\u97f3\u4e50</span><span>+\u00a520</span></div>}
                  {form.needSubtitles && <div className="flex justify-between"><span className="text-white/50">\u5b57\u5e55</span><span>+\u00a530</span></div>}
                  {(form.deadline === '24h') && <div className="flex justify-between"><span className="text-orange-300">\u52a0\u6025(24h)</span><span className="text-orange-300">+\u00a540</span></div>}
                  {(form.deadline === '48h') && <div className="flex justify-between"><span className="text-orange-300">\u52a0\u6025(48h)</span><span className="text-orange-300">+\u00a520</span></div>}
                  <div className="border-t border-white/10 pt-2 flex justify-between font-bold text-lg">
                    <span className="text-pink-300">\u6700\u7ec8\u62a5\u4ef7</span>
                    <span className="text-pink-300">\u00a5{totalPrice}</span>
                  </div>
                </div>
                <p className="text-xs text-white/30 text-center">* \u62a5\u4ef7\u4ec5\u4f9b\u53c2\u8003</p>
                <button onClick={handleConfirm} className="w-full py-3 bg-green-500 rounded-xl hover:bg-green-600 text-sm font-medium">
                  <CheckCircle className="w-4 h-4 inline mr-2" /> \u786e\u8ba4\u5efa\u5355
                </button>
                <button onClick={handleReset} className="w-full py-2 text-white/50 text-sm hover:text-white">\u91cd\u65b0\u91c7\u96c6</button>
              </div>
            )}

            {step === 'done' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm space-y-4">
                <div className="text-center py-6">
                  <CheckCircle className="w-16 h-16 text-green-400 mx-auto mb-4" />
                  <h3 className="text-xl font-bold text-green-400">\u8ba2\u5355\u5df2\u521b\u5efa!</h3>
                  <p className="text-white/50 text-sm mt-2">\u8ba2\u5355\u5df2\u81ea\u52a8\u8fdb\u5165\u540e\u53f0\u5f85\u6d3e\u5355</p>
                </div>
                <div className="bg-white/5 rounded-lg p-4 space-y-2 text-sm">
                  <div className="flex justify-between"><span className="text-white/50">\u8ba2\u5355\u53f7</span><span>#VID-{Date.now().toString(36).toUpperCase()}</span></div>
                  <div className="flex justify-between"><span className="text-white/50">\u7c7b\u578b</span><span>{form.videoType} ({form.duration})</span></div>
                  <div className="flex justify-between"><span className="text-white/50">\u98ce\u683c</span><span>{form.style}</span></div>
                  <div className="flex justify-between font-bold"><span className="text-pink-300">\u91d1\u989d</span><span className="text-pink-300">\u00a5{totalPrice}</span></div>
                </div>
                <button onClick={handleReset} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Sparkles className="w-4 h-4 inline mr-2" /> \u7ee7\u7eed\u63a5\u5355
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
