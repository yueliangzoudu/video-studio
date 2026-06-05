import base64

with open("_orig_client.b64", "r", encoding="utf-8-sig") as f:
    orig = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = orig.split("\n")
out = []
i = 0
while i < len(lines):
    line = lines[i]
    if "placeholder=" in line and "输入留言" in line and "disabled" in line:
        line = line.replace(
            "placeholder=\"输入留言...\" disabled={statusIdx >= 3}",
            "placeholder={isListening ? \"正在听...\" : \"输入留言...\"} disabled={statusIdx >= 3}"
        )
        # Write this line
        out.append(line)
        # Check if next line has the Send button
        nxt = lines[i+1] if i+1 < len(lines) else ""
        if "button onClick={handleSend}" in nxt:
            # Add Mic button before Send button
            indent = "              "
            out.append(indent + '<button onClick={toggleListening}')
            out.append(indent + '  className={"px-3 py-2.5 rounded-xl hover:bg-white/10 transition-all " + (isListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")}>')
            out.append(indent + '  <Mic className={"w-4 h-4 " + (isListening ? "text-red-400 animate-pulse" : "text-white/60")} />')
            out.append(indent + "</button>")
        i += 1
    else:
        out.append(line)
        i += 1

result = "\n".join(out)

# Add voice state vars
vv = '\n'
vv += '  // voice recognition\n'
vv += '  const [isListening, setIsListening] = useState(false);\n'
vv += '  const recognitionRef = useRef(null as any);\n'
vv += '  const toggleListening = () => {\n'
vv += '    if (isListening) {\n'
vv += '      if (recognitionRef.current) recognitionRef.current.stop();\n'
vv += '      setIsListening(false);\n'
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
vv += '      setMsgInput(p => p + e.results[0][0].transcript);\n'
vv += '      setIsListening(false);\n'
vv += '    };\n'
vv += '    rec.onend = () => setIsListening(false);\n'
vv += '    rec.start();\n'
vv += '    recognitionRef.current = rec;\n'
vv += '    setIsListening(true);\n'
vv += '  };\n'

result = result.replace(
    "  const [showConfirm, setShowConfirm] = useState(false);",
    "  const [showConfirm, setShowConfirm] = useState(false);" + vv
)

# Update imports
result = result.replace(
    "import { useState, useEffect } from 'react';",
    "import { useState, useEffect, useRef } from 'react';"
)
result = result.replace(
    "FileVideo } from 'lucide-react';",
    "FileVideo, Mic } from 'lucide-react';"
)

with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(result)

print("CLIENT: Done")
print("  useRef:", "useRef" in result)
print("  Mic:", "Mic" in result)
print("  toggleListening:", "toggleListening" in result)
print("  placeholder:", "正在听" in result)