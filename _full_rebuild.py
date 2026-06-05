import base64

# ===== RESTORE AND REBUILD ALL THREE PAGES CLEANLY =====

# --- CLIENT PAGE ---
with open("_orig_client.b64", "r", encoding="utf-8-sig") as f:
    client = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = client.split('\n')
out = []
for i, line in enumerate(lines):
    out.append(line)
    # Add voice vars after showConfirm
    if "  const [showConfirm, setShowConfirm] = useState(false);" in line:
        out.append("  // voice recognition")
        out.append("  const [isListening, setIsListening] = useState(false);")
        out.append("  const recognitionRef = useRef(null as any);")
        out.append("  const toggleListening = () => {")
        out.append("    if (isListening) {")
        out.append("      if (recognitionRef.current) recognitionRef.current.stop();")
        out.append("      setIsListening(false);")
        out.append("      return;")
        out.append("    }")
        out.append("    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;")
        out.append("    if (!SR) { alert('Browser does not support speech recognition'); return; }")
        out.append("    const rec = new SR();")
        out.append("    rec.lang = 'zh-CN';")
        out.append("    rec.continuous = false;")
        out.append("    rec.onresult = (e: any) => { setMsgInput(p => p + e.results[0][0].transcript); setIsListening(false); };")
        out.append("    rec.onend = () => setIsListening(false);")
        out.append("    rec.start();")
        out.append("    recognitionRef.current = rec;")
        out.append("    setIsListening(true);")
        out.append("  };")
    # Add useRef import
    if line == "import { useState, useEffect } from 'react';":
        out[-1] = "import { useState, useEffect, useRef } from 'react';"
    # Add Mic to lucide import
    if "FileVideo } from 'lucide-react';" in line:
        out[-1] = line.replace("FileVideo }", "FileVideo, Mic }")
    # Replace placeholder
    if 'placeholder="输入留言...' in line:
        out[-1] = line.replace(
            'placeholder="输入留言..." disabled={statusIdx >= 3}',
            'placeholder={isListening ? "正在听..." : "输入留言..."} disabled={statusIdx >= 3}'
        )
    # Add Mic button before Send button
    if '<button onClick={handleSend} disabled={statusIdx >= 3' in line:
        out.append("              <button onClick={toggleListening}")
        out.append('                className={"px-3 py-2.5 rounded-xl hover:bg-white/10 transition-all " + (isListening ? "bg-red-500/30 border border-red-500/50" : "bg-white/5")}>')
        out.append('                <Mic className={"w-4 h-4 " + (isListening ? "text-red-400 animate-pulse" : "text-white/60")} />')
        out.append("              </button>")

client = '\n'.join(out)
with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(client)
print("Client: REBUILT clean from original!")

# --- EDITOR PAGE ---
with open("_orig_editor.b64", "r", encoding="utf-8-sig") as f:
    editor = base64.b64decode(f.read().strip()).decode("utf-8-sig")

lines = editor.split('\n')
out = []
for i, line in enumerate(lines):
    out.append(line)
    # Add useRef import
    if line == "import { useState, useCallback, useEffect } from 'react';":
        out[-1] = "import { useState, useCallback, useEffect, useRef } from 'react';"
    # Add Mic to lucide import
    if "MessageSquare } from 'lucide-react';" in line:
        out[-1] = line.replace("MessageSquare } from", "MessageSquare, Mic } from")
    # Add voice vars after toast state
    if 'const [toast, setToast] = useState' in line:
        out.append("  const [editorIsListening, setEditorIsListening] = useState(false);")
        out.append("  const editorRecognitionRef = useRef(null as any);")
        out.append("  const editorToggleListening = () => {")
        out.append("    if (editorIsListening) {")
        out.append("      if (editorRecognitionRef.current) editorRecognitionRef.current.stop();")
        out.append("      setEditorIsListening(false);")
        out.append("      return;")
        out.append("    }")
        out.append("    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;")
        out.append("    if (!SR) { alert('Browser does not support speech recognition'); return; }")
        out.append("    const rec = new SR();")
        out.append("    rec.lang = 'zh-CN';")
        out.append("    rec.continuous = false;")
        out.append("    rec.onresult = (e: any) => { setChatInput(p => p + e.results[0][0].transcript); setEditorIsListening(false); };")
        out.append("    rec.onend = () => setEditorIsListening(false);")
        out.append("    rec.start();")
        out.append("    editorRecognitionRef.current = rec;")
        out.append("    setEditorIsListening(true);")
        out.append("  };")
    # Replace placeholder
    if 'placeholder="输入回复...' in line:
        out[-1] = line.replace('placeholder="输入回复..."', 'placeholder={editorIsListening ? "正在听..." : "输入回复..."}')
    # Add Mic button before send button
    if '<button onClick={sendChat} className="px-3 py-2 bg-pink-500' in line:
        out.append("              <button onClick={editorToggleListening} className={\"px-2 py-2 rounded-lg hover:bg-white/10 transition-all \" + (editorIsListening ? \"bg-red-500/30 border border-red-500/50\" : \"bg-white/5\")}>")
        out.append("                <Mic className={\"w-3 h-3 \" + (editorIsListening ? \"text-red-400 animate-pulse\" : \"text-white/60\")} />")
        out.append("              </button>")

editor = '\n'.join(out)
with open("src/app/editor/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(editor)
print("Editor: REBUILT clean from original!")

# --- ADMIN PAGE: restore to clean original state and re-apply only safe changes ---
# We need to restore admin too. Let's check if there's a backup
import os
backup_files = [f for f in os.listdir('.') if f.endswith('.b64')]
print("Available backups:", backup_files)

# Since we don't have a clean admin backup, let's check if we can git restore
import subprocess
result = subprocess.run(['git', 'show', 'HEAD~1:src/app/admin/page.tsx'], capture_output=True, encoding='utf-8-sig', cwd='.')
if result.returncode == 0:
    with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
        f.write(result.stdout)
    print("Admin: Restored from git!")
else:
    print("Admin: Could not restore from git, keeping current")