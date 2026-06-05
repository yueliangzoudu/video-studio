import base64

with open("_orig_editor.b64", "r", encoding="utf-8-sig") as f:
    orig = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = orig.split("\n")
out = []
i = 0
while i < len(lines):
    line = lines[i]
    if "输入回复" in line and "className" in line:
        # Replace placeholder
        line = line.replace(
            'placeholder="输入回复..."',
            'placeholder={editorIsListening ? "正在听..." : "输入回复..."}'
        )
        out.append(line)
        # Check if next line has the send button
        nxt = lines[i+1] if i+1 < len(lines) else ""
        if "onClick={sendChat}" in nxt:
            indent = "              "
            out.append(indent + '<button onClick={editorToggleListening}')
            out.append(indent + '  className={"px-2 py-2 rounded-lg hover:bg-white/10 transition-all " + (editorIsListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")}>')
            out.append(indent + '  <Mic className={"w-3 h-3 " + (editorIsListening ? "text-red-400 animate-pulse" : "text-white/60")} />')
            out.append(indent + "</button>")
        i += 1
    else:
        out.append(line)
        i += 1

result = "\n".join(out)

# Add voice state vars - insert after chatMessages state
vv = '\n'
vv += '  // voice recognition\n'
vv += '  const [editorIsListening, setEditorIsListening] = useState(false);\n'
vv += '  const editorRecognitionRef = useRef(null as any);\n'
vv += '  const editorToggleListening = () => {\n'
vv += '    if (editorIsListening) {\n'
vv += '      if (editorRecognitionRef.current) editorRecognitionRef.current.stop();\n'
vv += '      setEditorIsListening(false);\n'
vv += '      return;\n'
vv += '    }\n'
vv += '    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;\n'
vv += '    if (!SR) {\n'
vv += "      alert('Browser does not support speech recognition');\n"
vv += '      return;\n'
vv += '    }\n'
vv += '    const rec = new SR();\n'
vv += '    rec.lang = "zh-CN";\n'
vv += '    rec.continuous = false;\n'
vv += '    rec.onresult = (e: any) => {\n'
vv += '      setChatInput(p => p + e.results[0][0].transcript);\n'
vv += '      setEditorIsListening(false);\n'
vv += '    };\n'
vv += '    rec.onend = () => setEditorIsListening(false);\n'
vv += '    rec.start();\n'
vv += '    editorRecognitionRef.current = rec;\n'
vv += '    setEditorIsListening(true);\n'
vv += '  };\n'

result = result.replace(
    "  const [chatMessages, setChatMessages] = useState<any[]>([]);",
    "  const [chatMessages, setChatMessages] = useState<any[]>([]);  const [editorIsListening, setEditorIsListening] = useState(false);  const editorRecognitionRef = useRef(null as any);  const editorToggleListening = () => {\n    if (editorIsListening) {\n      if (editorRecognitionRef.current) editorRecognitionRef.current.stop();\n      setEditorIsListening(false);\n      return;\n    }\n    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;\n    if (!SR) { alert('Browser does not support speech recognition'); return; }\n    const rec = new SR();\n    rec.lang = 'zh-CN';\n    rec.continuous = false;\n    rec.onresult = (e: any) => { setChatInput(p => p + e.results[0][0].transcript); setEditorIsListening(false); };\n    rec.onend = () => setEditorIsListening(false);\n    rec.start();\n    editorRecognitionRef.current = rec;\n    setEditorIsListening(true);\n  };"
)

# Update imports
result = result.replace(
    "import { useState, useCallback, useEffect } from 'react';",
    "import { useState, useCallback, useEffect, useRef } from 'react';"
)
result = result.replace(
    "import { Package, TrendingUp, DollarSign, CheckCircle, Clock, Award, X, Upload, MessageSquare } from 'lucide-react';",
    "import { Package, TrendingUp, DollarSign, CheckCircle, Clock, Award, X, Upload, MessageSquare, Mic } from 'lucide-react';"
)

with open("src/app/editor/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(result)

print("EDITOR: Done")
print("  useRef:", "useRef" in result)
print("  Mic:", "Mic" in result)
print("  editorToggleListening:", "editorToggleListening" in result)
print("  placeholder:", "正在听" in result)