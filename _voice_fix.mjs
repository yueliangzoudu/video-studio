import fs from 'fs';
const clientPath = 'src/app/orders/[token]/page.tsx';
const editorPath = 'src/app/editor/page.tsx';
function addVoice(path, inputVar, listenVar, toggleVar) {
  let c = fs.readFileSync(path, 'utf8');
  const vc = '  const [' + listenVar + ', set' + listenVar + '] = useState(false);' + String.fromCharCode(10);
  vc += '  const ' + toggleVar + 'Ref = useRef(null as any);' + String.fromCharCode(10);
  vc += '  const ' + toggleVar + ' = () => {' + String.fromCharCode(10);
  vc += '    if (' + listenVar + ') { if (' + toggleVar + 'Ref.current) ' + toggleVar + 'Ref.current.stop(); set' + listenVar + '(false); return; }' + String.fromCharCode(10);
  vc += '    const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;' + String.fromCharCode(10);
  vc += '    if (!SR) return;' + String.fromCharCode(10);
  vc += '    const rec = new SR();' + String.fromCharCode(10);
  vc += '    rec.lang = ''zh-CN'';' + String.fromCharCode(10);
  vc += '    rec.continuous = false;' + String.fromCharCode(10);
  vc += '    rec.onresult = (e: any) => { set' + inputVar + '(p => p + e.results[0][0].transcript); set' + listenVar + '(false); };' + String.fromCharCode(10);
  vc += '    rec.onend = () => set' + listenVar + '(false);' + String.fromCharCode(10);
  vc += '    rec.start();' + String.fromCharCode(10);
  vc += '    ' + toggleVar + 'Ref.current = rec;' + String.fromCharCode(10);
  vc += '    set' + listenVar + '(true);' + String.fromCharCode(10);
  vc += '  };';
  const inputState = 'const [' + inputVar + ', set' + inputVar + '] = useState(';
  c = c.replace(inputState, inputState + String.fromCharCode(10) + vc);
  c = c.replace('import {', 'import { Mic, ');
  fs.writeFileSync(path, c, 'utf8');
  console.log('Added voice to ' + path);
}
addVoice(clientPath, 'msgInput', 'isListening', 'toggleListening');
addVoice(editorPath, 'chatInput', 'editorIsListening', 'editorToggleListening');
console.log('done');
