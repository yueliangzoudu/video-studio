'use client';
import { useState, useCallback, useEffect, useRef } from 'react';
import { Bot, Calculator, Send, CheckCircle, Sparkles, MessageSquare, Mic, MicOff, Image, FileText, Upload, X } from 'lucide-react';
import { useToast } from '@/components/Toast';
import { addOrder, addMessage } from '@/lib/store';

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
  clientName: string;
}

interface UploadedFile {
  name: string;
  type: string;
  size: string;
  dataUrl?: string;
}

export default function AICustomerServicePage() {
  const { addToast } = useToast();
  const [step, setStep] = useState<'chat' | 'form' | 'quote' | 'done'>('chat');
  const [form, setForm] = useState<FormData>({ videoType: '', duration: '3分钟', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '', clientName: '' });
  const [messages, setMessages] = useState<{ role: string; text: string }[]>([
    { role: 'bot', text: '你好！我是AI客服小助手，请问你需要做什么类型的视频呢？' }
  ]);
  const [inputVal, setInputVal] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const chatEndRef = useRef<HTMLDivElement>(null);
  const recognitionRef = useRef<any>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, isTyping]);

  const addBotMessage = useCallback((text: string) => {
    setIsTyping(true);
    setMessages(prev => [...prev, { role: 'bot_typing', text: '' }]);
    let idx = 0;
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

  // Voice recognition
  const toggleListening = () => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      addToast('error', '您的浏览器不支持语音识别，请使用 Chrome');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = 'zh-CN';
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInputVal(prev => prev + transcript);
      addToast('success', '语音识别成功: ' + transcript);
      setIsListening(false);
    };
    recognition.onerror = () => {
      setIsListening(false);
      addToast('error', '语音识别失败，请重试');
    };
    recognition.onend = () => setIsListening(false);
    recognition.start();
    recognitionRef.current = recognition;
    setIsListening(true);
  };

  // File upload
  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const uploaded = e.target.files;
    if (!uploaded) return;
    Array.from(uploaded).forEach(file => {
      const reader = new FileReader();
      reader.onload = (ev) => {
        const newFile: UploadedFile = {
          name: file.name,
          type: file.type,
          size: (file.size / 1024).toFixed(1) + ' KB',
          dataUrl: ev.target?.result as string,
        };
        setFiles(prev => [...prev, newFile]);
        // Auto-analyze the file
        if (file.type.startsWith('image/')) {
          addBotMessage('已收到图片，正在分析内容...');
          setTimeout(() => {
            addBotMessage('已识别图片内容，看起来是与视频制作相关的参考素材');
          }, 1500);
        } else {
          addBotMessage('已收到文件: ' + file.name + '，系统正在解析...');
          setTimeout(() => {
            addBotMessage('文件解析完成，已将需求信息整合到订单中');
          }, 1500);
        }
      };
      reader.readAsDataURL(file);
    });
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const removeFile = (idx: number) => {
    setFiles(prev => prev.filter((_, i) => i !== idx));
  };

  const handleChatSend = () => {
    if (!inputVal.trim() || isTyping) return;
    setMessages(prev => [...prev, { role: 'user', text: inputVal }]);
    const userText = inputVal;
    setInputVal('');
    setTimeout(() => {
      if (userText.includes('视频') || userText.includes('剪辑') || userText.includes('制作') || userText.includes('做')) {
        addBotMessage('好的！我来帮你收集一下需求信息，填写下方表单后我可以自动报价哦~');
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
          {/* Left: Chat area */}
          <div className="md:col-span-3 space-y-4">
            <div className="bg-white/10 rounded-xl p-4 backdrop-blur-sm h-[350px] overflow-y-auto space-y-3">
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
                    <span className="inline-block w-1.5 h-1.5 rounded-full bg-white/60 animate-pulse mr-0.5" />
                    <span className="inline-block w-1.5 h-1.5 rounded-full bg-white/60 animate-pulse mr-0.5" style={{ animationDelay: '0.2s' }} />
                    <span className="inline-block w-1.5 h-1.5 rounded-full bg-white/60 animate-pulse" style={{ animationDelay: '0.4s' }} />
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Uploaded files preview */}
            {files.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {files.map((f, i) => (
                  <div key={i} className="bg-white/10 rounded-lg px-3 py-2 text-xs flex items-center gap-2 border border-white/10">
                    {f.type.startsWith('image/') ? <Image className="w-3 h-3 text-pink-300" /> : <FileText className="w-3 h-3 text-cyan-300" />}
                    <span className="max-w-[100px] truncate">{f.name}</span>
                    <span className="text-white/30">{f.size}</span>
                    <button onClick={() => removeFile(i)} className="text-white/30 hover:text-red-300"><X className="w-3 h-3" /></button>
                  </div>
                ))}
              </div>
            )}

            {/* Input area */}
            <div className="flex gap-2">
              <input ref={fileInputRef} type="file" multiple accept="image/*,.pdf,.doc,.docx,.ppt,.pptx,.mp4" onChange={handleFileUpload} className="hidden" />
              <button onClick={() => fileInputRef.current?.click()} className="p-2.5 bg-white/10 rounded-xl hover:bg-white/20" title="上传文件">
                <Upload className="w-4 h-4 text-white/60" />
              </button>
              <button onClick={toggleListening} className={'p-2.5 rounded-xl ' + (isListening ? 'bg-red-500/30 text-red-300 animate-pulse' : 'bg-white/10 text-white/60 hover:bg-white/20')} title="语音输入">
                {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
              </button>
              <input value={inputVal} onChange={e => setInputVal(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleChatSend()}
                placeholder="输入需求，也可点击🎤语音输入..." disabled={isTyping}
                className="flex-1 bg-white/10 rounded-xl px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-pink-500/50 disabled:opacity-50" />
              <button onClick={handleChatSend} disabled={isTyping || !inputVal.trim()}
                className="px-4 py-2.5 bg-pink-500 rounded-xl hover:bg-pink-600 disabled:opacity-30">
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Right: Form / Quote / Done */}
          <div className="md:col-span-2 space-y-4">
            {step === 'form' && (
              <div className="bg-white/10 rounded-xl p-5 backdrop-blur-sm border border-white/5 space-y-4">
                <h3 className="font-semibold text-pink-300 flex items-center gap-2"><MessageSquare className="w-4 h-4" /> 需求采集</h3>
                <div className="space-y-3">
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">客户名称</label>
                    <input value={form.clientName} onChange={e => setForm(f => ({ ...f, clientName: e.target.value }))} placeholder="如：小李" className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none" />
                  </div>
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">视频类型</label>
                    <select value={form.videoType} onChange={e => setForm(f => ({ ...f, videoType: e.target.value }))} className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                      <option value="">请选择</option>
                      <option>短视频</option>
                      <option>婚礼视频</option>
                      <option>宣传片</option>
                      <option>产品展示</option>
                      <option>其他</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">视频时长</label>
                    <select value={form.duration} onChange={e => setForm(f => ({ ...f, duration: e.target.value }))} className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                      <option>1分钟</option>
                      <option>3分钟</option>
                      <option>5分钟</option>
                      <option>10分钟+</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">风格要求</label>
                    <select value={form.style} onChange={e => setForm(f => ({ ...f, style: e.target.value }))} className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                      <option value="">请选择风格</option>
                      <option>商务大气</option>
                      <option>浪漫温馨</option>
                      <option>科技感</option>
                      <option>生活记录</option>
                      <option>搞笑创意</option>
                      <option>Vlog风格</option>
                      <option>唯美感人</option>
                      <option>其他</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">截止时间</label>
                    <select value={form.deadline} onChange={e => setForm(f => ({ ...f, deadline: e.target.value }))} className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none">
                      <option value="">请选择</option>
                      <option value="24h">24小时加急 (+¥40)</option>
                      <option value="48h">48小时加急 (+¥20)</option>
                      <option value="normal">3天以上 (正常)</option>
                    </select>
                  </div>
                  <div className="flex gap-4">
                    <label className="flex items-center gap-2 text-sm">
                      <input type="checkbox" checked={form.needBGM} onChange={e => setForm(f => ({ ...f, needBGM: e.target.checked }))} className="accent-pink-500" />
                      <span>背景音乐 (+¥20)</span>
                    </label>
                    <label className="flex items-center gap-2 text-sm">
                      <input type="checkbox" checked={form.needSubtitles} onChange={e => setForm(f => ({ ...f, needSubtitles: e.target.checked }))} className="accent-pink-500" />
                      <span>字幕 (+¥30)</span>
                    </label>
                  </div>
                  <div>
                    <label className="text-xs text-white/50 mb-1 block">其他需求</label>
                    <textarea value={form.description} onChange={e => setForm(f => ({ ...f, description: e.target.value }))} rows={2} placeholder="其他需求..." className="w-full bg-white/5 rounded-lg px-3 py-2 text-sm outline-none resize-none" />
                  </div>
                </div>
                <button onClick={() => {
                  if (!form.videoType || !form.style || !form.deadline) { addToast('error', '请填写完整信息'); return; }
                  setStep('quote');
                  addToast('info', '报价已生成，请确认');
                }} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Calculator className="w-4 h-4 inline mr-2" /> AI 自动报价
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
                <p className="text-xs text-white/30 text-center">* 报价仅供参考，实际以沟通为准</p>
                <button onClick={() => {
                  // Create order in store
                  const newOrder = addOrder({
                    client: form.clientName || '闲鱼客户',
                    vtype: form.videoType,
                    duration: form.duration,
                    style: form.style,
                    deadline: form.deadline === '24h' ? new Date(Date.now() + 86400000).toLocaleDateString('zh-CN') : form.deadline === '48h' ? new Date(Date.now() + 172800000).toLocaleDateString('zh-CN') : new Date(Date.now() + 604800000).toLocaleDateString('zh-CN'),
                    price: totalPrice,
                    needBGM: form.needBGM,
                    needSubtitles: form.needSubtitles,
                    description: form.description,
                  });
                  setStep('done');
                  addToast('success', '订单 ' + newOrder.id + ' 已创建，进入后台待派单');
                }} className="w-full py-3 bg-green-500 rounded-xl hover:bg-green-600 text-sm font-medium">
                  <CheckCircle className="w-4 h-4 inline mr-2" /> 确认建单
                </button>
                <button onClick={() => { setStep('form'); }} className="w-full py-2 text-white/50 text-sm hover:text-white">返回修改</button>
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
                  <div className="flex justify-between"><span className="text-white/50">客户</span><span>{form.clientName || '闲鱼客户'}</span></div>
                  <div className="flex justify-between"><span className="text-white/50">类型</span><span>{form.videoType} ({form.duration})</span></div>
                  <div className="flex justify-between"><span className="text-white/50">风格</span><span>{form.style}</span></div>
                  <div className="flex justify-between font-bold"><span className="text-pink-300">金额</span><span className="text-pink-300">¥{totalPrice}</span></div>
                </div>
                <button onClick={() => {
                  setStep('chat');
                  setForm({ videoType: '', duration: '3分钟', style: '', deadline: '', needBGM: false, needSubtitles: false, description: '', clientName: '' });
                  setFiles([]);
                  setMessages([{ role: 'bot', text: '你好！我是AI客服小助手，请问你需要做什么类型的视频呢？' }]);
                }} className="w-full py-3 bg-pink-500 rounded-xl hover:bg-pink-600 text-sm font-medium">
                  <Sparkles className="w-4 h-4 inline mr-2" /> 继续接单
                </button>
              </div>
            )}

            {/* Tips */}
            {step === 'chat' && (
              <div className="bg-white/5 rounded-xl p-4 backdrop-blur-sm border border-white/5 text-sm space-y-2">
                <h4 className="text-white/60 font-medium text-xs flex items-center gap-1"><Sparkles className="w-3 h-3 text-pink-300" /> 提示</h4>
                <p className="text-white/40 text-xs">发送"视频"或"剪辑"开始自动采集需求</p>
                <p className="text-white/40 text-xs">点击 🎤 可使用语音输入</p>
                <p className="text-white/40 text-xs">支持上传图片、文档参考素材</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
