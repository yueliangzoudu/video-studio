import base64

# ===== CLEAN CLIENT PAGE FIX =====
with open("_orig_client.b64", "r", encoding="utf-8-sig") as f:
    orig = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = orig.split('\n')
result = []

# Track state
i = 0
while i < len(lines):
    line = lines[i]
    
    # 1. Add useRef to import
    if line == "import { useState, useEffect } from 'react';":
        result.append("import { useState, useEffect, useRef } from 'react';")
        i += 1
        continue
    
    # 2. Add Mic to lucide import
    if "FileVideo } from 'lucide-react';" in line:
        line = line.replace("FileVideo }", "FileVideo, Mic }")
    
    # 3. Add voice state vars + mount animation after showConfirm
    if "  const [showConfirm, setShowConfirm] = useState(false);" in line:
        result.append(line)
        result.append('  const [mounted, setMounted] = useState(false);')
        result.append('  useEffect(() => { setMounted(true); }, []);')
        result.append('  // voice recognition')
        result.append('  const [isListening, setIsListening] = useState(false);')
        result.append('  const recognitionRef = useRef(null as any);')
        result.append('  const toggleListening = () => {')
        result.append('    if (isListening) {')
        result.append('      if (recognitionRef.current) recognitionRef.current.stop();')
        result.append('      setIsListening(false);')
        result.append('      return;')
        result.append('    }')
        result.append('    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;')
        result.append('    if (!SR) { alert("Browser does not support speech recognition"); return; }')
        result.append('    const rec = new SR();')
        result.append('    rec.lang = "zh-CN";')
        result.append('    rec.continuous = false;')
        result.append('    rec.onresult = (e: any) => {')
        result.append('      setMsgInput(p => p + e.results[0][0].transcript);')
        result.append('      setIsListening(false);')
        result.append('    };')
        result.append('    rec.onend = () => setIsListening(false);')
        result.append('    rec.start();')
        result.append('    recognitionRef.current = rec;')
        result.append('    setIsListening(true);')
        result.append('  };')
        i += 1
        continue
    
    # 4. Replace placeholder in input
    if 'placeholder="输入留言...' in line:
        line = line.replace(
            'placeholder="输入留言..." disabled={statusIdx >= 3}',
            'placeholder={isListening ? "正在听..." : "输入留言..."} disabled={statusIdx >= 3}'
        )
    
    # 5. Add Mic button before the Send button
    if '<button onClick={handleSend} disabled={statusIdx >= 3' in line:
        result.append('              <button onClick={toggleListening}')
        result.append('                className={"px-3 py-2.5 rounded-xl hover:bg-white/10 transition-all " + (isListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")}>')
        result.append('                <Mic className={"w-4 h-4 " + (isListening ? "text-red-400 animate-pulse" : "text-white/60")} />')
        result.append('              </button>')
    
    result.append(line)
    i += 1

final = '\n'.join(result)

# Add animation class to main container
final = final.replace(
    '<div className="max-w-2xl mx-auto">',
    '<div className="max-w-2xl mx-auto animate-scale-in">'
)

# Add animation wrapper to tab content
final = final.replace(
    '        {activeTab === 0 && (\n          <div className="bg-white/5 rounded-2xl p-4 border border-white/10 mb-4">',
    '        {activeTab === 0 && (\n          <div className="bg-white/5 rounded-2xl p-4 border border-white/10 mb-4 animate-fade-in-up">'
)

with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(final)

print("Client page: CLEAN rewrite complete!")
print("  Lines:", final.count('\n'))
print("  useRef:", "useRef" in final)
print("  toggleListening:", "toggleListening" in final)
print("  Mic:", "Mic" in final)
print("  animate-scale-in:", "animate-scale-in" in final)
print("  正在听:", "正在听" in final)

# ===== CLEAN EDITOR PAGE FIX =====
with open("_orig_editor.b64", "r", encoding="utf-8-sig") as f:
    orig = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = orig.split('\n')
result = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # 1. Add useRef to import
    if line == "import { useState, useCallback, useEffect } from 'react';":
        result.append("import { useState, useCallback, useEffect, useRef } from 'react';")
        i += 1
        continue
    
    # 2. Add Mic to lucide import
    if "MessageSquare } from 'lucide-react';" in line:
        line = line.replace("MessageSquare } from", "MessageSquare, Mic } from")
    
    # 3. Add voice vars + mount after toast state
    if 'const [toast, setToast] = useState' in line:
        result.append(line)
        result.append('  const [mounted, setMounted] = useState(false);')
        result.append('  useEffect(() => { setMounted(true); }, []);')
        result.append('  // voice recognition')
        result.append('  const [editorIsListening, setEditorIsListening] = useState(false);')
        result.append('  const editorRecognitionRef = useRef(null as any);')
        result.append('  const editorToggleListening = () => {')
        result.append('    if (editorIsListening) {')
        result.append('      if (editorRecognitionRef.current) editorRecognitionRef.current.stop();')
        result.append('      setEditorIsListening(false);')
        result.append('      return;')
        result.append('    }')
        result.append('    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;')
        result.append('    if (!SR) { alert("Browser does not support speech recognition"); return; }')
        result.append('    const rec = new SR();')
        result.append('    rec.lang = "zh-CN";')
        result.append('    rec.continuous = false;')
        result.append('    rec.onresult = (e: any) => {')
        result.append('      setChatInput(p => p + e.results[0][0].transcript);')
        result.append('      setEditorIsListening(false);')
        result.append('    };')
        result.append('    rec.onend = () => setEditorIsListening(false);')
        result.append('    rec.start();')
        result.append('    editorRecognitionRef.current = rec;')
        result.append('    setEditorIsListening(true);')
        result.append('  };')
        i += 1
        continue
    
    # 4. Replace placeholder
    if 'placeholder="输入回复...' in line:
        line = line.replace(
            'placeholder="输入回复..."',
            'placeholder={editorIsListening ? "正在听..." : "输入回复..."}'
        )
    
    # 5. Add Mic button before send button
    if '<button onClick={sendChat} className="px-3 py-2 bg-pink-500' in line:
        result.append('              <button onClick={editorToggleListening} className={"px-2 py-2 rounded-lg hover:bg-white/10 transition-all " + (editorIsListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")} >')
        result.append('                <Mic className={"w-3 h-3 " + (editorIsListening ? "text-red-400 animate-pulse" : "text-white/60")} />')
        result.append('              </button>')
    
    result.append(line)
    i += 1

final = '\n'.join(result)

# Add animation
final = final.replace(
    '<div className="max-w-4xl mx-auto"',
    '<div className="max-w-4xl mx-auto animate-scale-in"'
)

with open("src/app/editor/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(final)

print("\nEditor page: CLEAN rewrite complete!")
print("  Lines:", final.count('\n'))
print("  useRef:", "useRef" in final)
print("  editorToggleListening:", "editorToggleListening" in final)
print("  animate-scale-in:", "animate-scale-in" in final)
print("  正在听:", "正在听" in final)