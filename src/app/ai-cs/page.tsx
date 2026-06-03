'use client';
import { useState } from 'react';
import { Bot, Calculator, FileText, Send, CheckCircle, Sparkles, MessageSquare } from 'lucide-react';
import { useToast } from '@/components/Toast';;

const priceRules: Record<string, { base: number; pages: Record<string, number> }> = {
  '\u6bd5\u4e1a\u7b54\u8fa9': { base: 79, pages: { '10-15': 0, '16-20': 10, '21-30': 25, '31+': 40 } },
  '\u5546\u4e1a\u8ba1\u5212\u4e66': { base: 99, pages: { '10-15': 0, '16-20': 15, '21-30': 30, '31+': 50 } },
  '\u5de5\u4f5c\u603b\u7ed3': { base: 59, pages: { '10-15': 0, '16-20': 8, '21-30': 20, '31+': 35 } },
  '\u4ea7\u54c1\u4ecb\u7ecd': { base: 69, pages: { '10-15': 0, '16-20': 10, '21-30': 22, '31+': 38 } },
  '\u5176\u4ed6': { base: 69, pages: { '10-15': 0, '16-20': 10, '21-30': 22, '31+': 38 } },
};

function calcPrice(pptType: string, pages: string, needResearch: boolean, needData: boolean, deadline: string): number {
  const rule = priceRules[pptType] || priceRules['\u5176\u4ed6'];
  const pageAddon = rule.pages[pages] || 0;
  let total = rule.base + pageAddon;
  if (needResearch) total += 20;
  if (needData) total += 30;
  if (deadline === '24h') total += 30;
  if (deadline === '48h') total += 15;
  return total;
}

function getPageAddon(pptType: string, pages: string): number {
  const rule = priceRules[pptType] || priceRules['\u5176\u4ed6'];
  return rule.pages[pages] || 0;
}

interface FormData {
  pptType: string;
  pages: string;
  style: string;
  deadline: string;
  needResearch: boolean;
  needData: boolean;
  description: string;
}

export default function AICustomerServicePage() {
  const { addToast } = useToast();
  const [step, setStep] = useState<'chat' | 'form' | 'quote' | 'done'>('chat');
  const [form, setForm] = useState<FormData>({
    pptType: '', pages: '10-15', style: '', deadline: '',
    needResearch: false, needData: false, description: '',
  });
  const [messages, setMessages] = useState([
    { role: 'bot', text: '\u4f60\u597d! \u6211\u662fAI\u5ba2\u670d\u5c0f\u52a9\u624b\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u505a\u4ec0\u4e48\u7c7b\u578b\u7684PPT\u5462\uff1f' },
  ]);
  const [inputVal, setInputVal] = useState('');

  const handleChatSend = () => {
    if (!inputVal.trim()) return;
    setMessages(prev => [...prev, { role: 'user', text: inputVal }]);
    const userText = inputVal;
    setInputVal('');
    setTimeout(() => {
      if (userText.includes('PPT') || userText.includes('ppt') || userText.includes('\u5236\u4f5c') || userText.includes('\u505a')) {
        setMessages(prev => [...prev, { role: 'bot', text: '\u597d\u7684! \u6211\u6765\u5e2e\u4f60\u6536\u96c6\u4e00\u4e0b\u9700\u6c42\u4fe1\u606f\uff0c\u586b\u5199\u4e0b\u65b9\u8868\u5355\u540e\u6211\u53ef\u4ee5\u81ea\u52a8\u62a5\u4ef7\u54e6~' }]);
        setStep('form');
      } else {
        setMessages(prev => [...prev, { role: 'bot', text: '\u6211\u662fPPT\u5236\u4f5cAI\u5ba2\u670d\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u5236\u4f5cPPT\u5417\uff1f\u8f93\u5165\u201c\u505aPPT\u201d\u6216\u201c\u5236\u4f5c\u201d\u5f00\u59cb~' }]);
      }
    }, 800);
  };

  const handleFormSubmit = () => {
    if (!form.pptType || !form.style || !form.deadline) return;
    setStep('quote');
    addToast('info', '\\u62a5\\u4ef7\\u5df2\\u751f\\u6210\\uff0c\\u8bf7\\u786e\\u8ba4');
  };

  const handleConfirm = () => { setStep('done');
    addToast('success', '\\u8ba2\\u5355\\u5df2\\u521b\\u5efa\\uff0c\\u5df2\\u8fdb\\u5165\\u540e\\u53f0\\u5f85\\u6d3e\\u5355');
  };

  const handleReset = () => {
    setStep('chat');
    setForm({ pptType: '', pages: '10-15', style: '', deadline: '', needResearch: false, needData: false, description: '' });
    setMessages([{ role: 'bot', text: '\u4f60\u597d! \u6211\u662fAI\u5ba2\u670d\u5c0f\u52a9\u624b\uff0c\u8bf7\u95ee\u4f60\u9700\u8981\u505a\u4ec0\u4e48\u7c7b\u578b\u7684PPT\u5462\uff1f' }]);
  };

  const totalPrice = calcPrice(form.pptType, form.pages, form.needResearch, form.needData, form.deadline);
  const baseRule = priceRules[form.pptType] || priceRules['\u5176\u4ed6'];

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
                  <label className="text-xs text-white/50 block mb-1">PPT\u7c7b\u578b</label>
                  <select value={form.pptType} onChange={e => setForm(p => ({ ...p, pptType: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="">\u8bf7\u9009\u62e9</option>
                    <option value="\u6bd5\u4e1a\u7b54\u8fa9">\u6bd5\u4e1a\u7b54\u8fa9</option>
                    <option value="\u5546\u4e1a\u8ba1\u5212\u4e66">\u5546\u4e1a\u8ba1\u5212\u4e66</option>
                    <option value="\u5de5\u4f5c\u603b\u7ed3">\u5de5\u4f5c\u603b\u7ed3</option>
                    <option value="\u4ea7\u54c1\u4ecb\u7ecd">\u4ea7\u54c1\u4ecb\u7ecd</option>
                    <option value="\u5176\u4ed6">\u5176\u4ed6</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u9875\u6570</label>
                  <select value={form.pages} onChange={e => setForm(p => ({ ...p, pages: e.target.value }))}
                    className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                    <option value="10-15">10-15\u9875</option>
                    <option value="16-20">16-20\u9875</option>
                    <option value="21-30">21-30\u9875</option>
                    <option value="31+">31\u9875\u4ee5\u4e0a</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs text-white/50 block mb-1">\u98ce\u683c\u8981\u6c42</label>
                  <input value={form.style} onChange={e => setForm(p => ({ ...p, style: e.target.value }))}
                    placeholder="\u5982\uff1a\u5546\u52a1\u7b80\u7ea6\u3001\u79d1\u6280\u98ce\u3001\u5b66\u672f\u4e25\u8c28..."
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
                    <input type="checkbox" checked={form.needResearch} onChange={e => setForm(p => ({ ...p, needResearch: e.target.checked }))}
                      className="accent-pink-500" />
                    \u9700\u8981\u67e5\u8d44\u6599 (+20\u5143)
                  </label>
                  <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={form.needData} onChange={e => setForm(p => ({ ...p, needData: e.target.checked }))}
                      className="accent-pink-500" />
                    \u9700\u8981\u6570\u636e\u5206\u6790 (+30\u5143)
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
                    <span className="text-white/50">\u57fa\u7840\u4ef7</span>
                    <span>\u00a5{baseRule.base}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/50">\u9875\u6570\u9644\u52a0</span>
                    <span>\u00a5{getPageAddon(form.pptType, form.pages)}</span>
                  </div>
                  {form.needResearch && <div className="flex justify-between"><span className="text-white/50">\u67e5\u8d44\u6599</span><span>+\u00a520</span></div>}
                  {form.needData && <div className="flex justify-between"><span className="text-white/50">\u6570\u636e\u5206\u6790</span><span>+\u00a530</span></div>}
                  {(form.deadline === '24h') && <div className="flex justify-between"><span className="text-orange-300">\u52a0\u6025(24h)</span><span className="text-orange-300">+\u00a530</span></div>}
                  {(form.deadline === '48h') && <div className="flex justify-between"><span className="text-orange-300">\u52a0\u6025(48h)</span><span className="text-orange-300">+\u00a515</span></div>}
                  <div className="border-t border-white/10 pt-2 flex justify-between font-bold text-lg">
                    <span className="text-pink-300">\u6700\u7ec8\u62a5\u4ef7</span>
                    <span className="text-pink-300">\u00a5{totalPrice}</span>
                  </div>
                </div>
                <p className="text-xs text-white/30 text-center">* \u62a5\u4ef7\u4ec5\u4f9b\u53c2\u8003\uff0c\u6700\u7ec8\u4ef7\u683c\u4ee5\u4eba\u5de5\u786e\u8ba4\u4e3a\u51c6</p>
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
                  <div className="flex justify-between"><span className="text-white/50">\u8ba2\u5355\u53f7</span><span>#PPT-{Date.now().toString(36).toUpperCase()}</span></div>
                  <div className="flex justify-between"><span className="text-white/50">\u7c7b\u578b</span><span>{form.pptType} ({form.pages}\u9875)</span></div>
                  <div className="flex justify-between"><span className="text-white/50">\u98ce\u683c</span><span>{form.style}</span></div>
                  <div className="flex justify-between"><span className="text-white/50">\u622a\u6b62</span><span>{{'24h': '24\u5c0f\u65f6\u52a0\u6025', '48h': '48\u5c0f\u65f6', '3d': '3\u5929', '5d': '5\u5929', '7d+': '7\u5929\u4ee5\u4e0a'}[form.deadline] || ''}</span></div>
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
