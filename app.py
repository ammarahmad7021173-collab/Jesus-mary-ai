import asyncio, aiohttp, json, os, datetime, base64, io
from http.server import HTTPServer, BaseHTTPRequestHandler
from pypdf import PdfReader

API_KEY = os.environ.get("OPENROUTER_API_KEY", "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")
OPENROUTER_URL = "https://openrouter." + "ai/api/v1/chat/completions"

TEXT_MODELS = [
    "openrouter/free",
    "google/gemini-2.0-flash-exp:free",
    "deepseek/deepseek-r1:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "qwen/qwen-2.5-72b-instruct:free"
]

VISION_MODELS = [
    "google/gemini-2.0-flash-exp:free",
    "openrouter/free"
]

HTML_UI = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Jesus Mary AI</title>
<meta name="theme-color" content="#070b14">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
  body { background: #070b14; color: #e2e8f0; height: 100dvh; display: flex; flex-direction: column; }
  header { background: linear-gradient(135deg, #0f172a, #1e1b4b); padding: 12px 16px; border-bottom: 1px solid #38bdf844; display: flex; align-items: center; justify-content: space-between; }
  .brand { display: flex; align-items: center; gap: 10px; }
  .logo-orb { width: 38px; height: 38px; border-radius: 50%; background: radial-gradient(circle, #fde047, #38bdf8, #4f46e5); display: flex; align-items: center; justify-content: center; font-weight: bold; color: #070b14; }
  .brand h1 { font-size: 17px; color: #fde047; }
  .brand p { font-size: 10px; color: #94a3b8; }
  .badge { background: #10b98122; color: #34d399; border: 1px solid #10b98155; padding: 3px 9px; border-radius: 20px; font-size: 10px; }
  #chat-box { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 12px; }
  .msg { max-width: 88%; padding: 13px; border-radius: 16px; line-height: 1.6; font-size: 15px; white-space: pre-wrap; word-wrap: break-word; }
  .user-msg { align-self: flex-end; background: #2563eb; color: #fff; }
  .ai-msg { align-self: flex-start; background: #111827; border: 1px solid #1e293b; color: #f8fafc; }
  .ai-header { display: flex; justify-content: space-between; margin-bottom: 8px; padding-bottom: 6px; border-bottom: 1px solid #1e293b; font-size: 11px; color: #38bdf8; }
  .speak-btn { background: #1e293b; border: none; color: #fde047; padding: 4px 10px; border-radius: 12px; font-size: 11px; cursor: pointer; }
  .preview-bar { padding: 8px 14px; background: #0f172a; display: none; justify-content: space-between; font-size: 12px; color: #38bdf8; }
  .input-area { background: #0f172a; padding: 8px; display: flex; align-items: center; gap: 6px; }
  .icon-btn { width: 38px; height: 38px; border-radius: 50%; border: 1px solid #334155; background: #1e293b; color: #fff; font-size: 16px; flex-shrink: 0; transition: all 0.25s ease; cursor: pointer; }
  .icon-btn:active, .icon-btn.active-bubble { background: #2563eb !important; border-color: #fde047 !important; box-shadow: 0 0 16px #38bdf8, 0 0 6px #fde047; transform: scale(1.12); }
  textarea { flex: 1; background: #1e293b; border: 1px solid #334155; border-radius: 20px; padding: 9px 12px; color: #fff; font-size: 14px; resize: none; height: 42px; }
  .send-btn { background: #2563eb; border: none; font-weight: bold; }
  #wave-bar { display: none; align-items: center; justify-content: center; gap: 5px; padding: 10px; background: linear-gradient(90deg, #0f172a, #1e1b4b, #0f172a); border-top: 1px solid #38bdf855; color: #fde047; font-size: 13px; font-weight: 600; }
  .wave { width: 4px; height: 14px; background: #38bdf8; border-radius: 4px; animation: eq 0.6s infinite alternate; }
  .wave:nth-child(2) { animation-delay: 0.15s; background: #fde047; }
  .wave:nth-child(3) { animation-delay: 0.3s; }
  .wave:nth-child(4) { animation-delay: 0.45s; background: #fde047; }
  .wave:nth-child(5) { animation-delay: 0.2s; }
  @keyframes eq { 0% { height: 6px; } 100% { height: 24px; } }
</style>
</head>
<body>
<header>
  <div class="brand"><div class="logo-orb">JM</div><div><h1>Jesus Mary AI</h1><p>Next-Gen Universal Intelligence</p></div></div>
  <div class="badge">LIVE</div>
</header>
<div id="chat-box">
  <div class="msg ai-msg"><div class="ai-header"><span>JESUS MARY AI — MASTER SYSTEM</span></div>Khush Aamdeed! Neeche 📷 se <b>Chart/Image</b> aur 📄 se <b>PDF/Documents</b> attach karein, 🎤 se bol kar baat karein, ya koi bhi sawal poochein.</div>
</div>
<div id="wave-bar"><div class="wave"></div><div class="wave"></div><div class="wave"></div><div class="wave"></div><div class="wave"></div><span style="margin-left:8px;">Listening... Boliyay (Voice Recording Active)</span></div>
<div class="preview-bar" id="preview-bar"><span id="file-name">File ready</span><button onclick="clearFile()" style="background:none;border:none;color:#ef4444;">Remove</button></div>
<div class="input-area">
  <input type="file" id="img-input" accept="image/*,video/*" style="display:none" onchange="handleFile(this)">
  <input type="file" id="doc-input" accept=".pdf,.txt,.csv,.doc,.docx,.json,application/pdf,text/plain" style="display:none" onchange="handleFile(this)">
  <button class="icon-btn" id="btn-img" onclick="selectBtn('btn-img');document.getElementById('img-input').click()">📷</button>
  <button class="icon-btn" id="btn-doc" onclick="selectBtn('btn-doc');document.getElementById('doc-input').click()">📄</button>
  <button class="icon-btn" id="mic-btn" onclick="toggleVoice()">🎤</button>
  <textarea id="prompt-input" placeholder="Sawal likhein..."></textarea>
  <button class="icon-btn send-btn" onclick="sendMessage()">➤</button>
</div>
<script>
let attachedFile = null;
const chatBox = document.getElementById('chat-box');
window.onload = () => { const s = localStorage.getItem('jm_history'); if(s) chatBox.innerHTML = s; chatBox.scrollTop = chatBox.scrollHeight; };
function selectBtn(id) { document.querySelectorAll('.icon-btn').forEach(b => b.classList.remove('active-bubble')); if(id) document.getElementById(id).classList.add('active-bubble'); }
function handleFile(inp) { const f = inp.files[0]; if(!f) return; const r = new FileReader(); r.onload = () => { attachedFile = {name: f.name, type: f.type, data: r.result}; document.getElementById('file-name').innerText = f.name; document.getElementById('preview-bar').style.display = 'flex'; }; r.readAsDataURL(f); }
function clearFile() { attachedFile = null; document.getElementById('preview-bar').style.display = 'none'; selectBtn(null); }
function speakText(btn) { const txt = btn.parentElement.parentElement.innerText.replace('Sunain','').replace('JESUS MARY AI — FINAL VERDICT',''); window.speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(txt); u.lang = /[\u0600-\u06FF]/.test(txt) ? 'ur-PK' : 'en-US'; window.speechSynthesis.speak(u); }
function toggleVoice() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR) { alert("Mic permission allow karein ya keyboard mic use karein."); return; }
  const rec = new SR(); rec.interimResults = true; selectBtn('mic-btn'); document.getElementById('wave-bar').style.display = 'flex';
  rec.onresult = (e) => { document.getElementById('prompt-input').value = e.results[0][0].transcript; };
  rec.onerror = () => { selectBtn(null); document.getElementById('wave-bar').style.display = 'none'; };
  rec.onend = () => { selectBtn(null); document.getElementById('wave-bar').style.display = 'none'; };
  rec.start();
}
async function sendMessage() {
  const inp = document.getElementById('prompt-input'); const txt = inp.value.trim(); if(!txt && !attachedFile) return;
  const uDiv = document.createElement('div'); uDiv.className = 'msg user-msg'; uDiv.innerText = (attachedFile ? `[File: ${attachedFile.name}]\n` : '') + txt; chatBox.appendChild(uDiv);
  const lDiv = document.createElement('div'); lDiv.className = 'msg ai-msg'; lDiv.innerText = 'Tamam AI engines se data verify ho raha hai...'; chatBox.appendChild(lDiv); chatBox.scrollTop = chatBox.scrollHeight;
  const payload = {prompt: txt || "Analyze this attached file/chart in complete detail.", file: attachedFile}; inp.value = ''; clearFile();
  try {
    const res = await fetch('/ask', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)}); const data = await res.json();
    lDiv.innerHTML = `<div class="ai-header"><span>JESUS MARY AI — FINAL VERDICT</span><button class="speak-btn" onclick="speakText(this)">Sunain</button></div>` + data.reply;
    localStorage.setItem('jm_history', chatBox.innerHTML);
  } catch(e) { lDiv.innerText = 'Error: Dobara koshish karein.'; }
  chatBox.scrollTop = chatBox.scrollHeight;
}
</script>
</body>
</html>"""

async def get_live_markets():
    try:
        async with aiohttp.ClientSession() as s:
            u = "https://api.coingecko." + "com/api/v3/simple/price?ids=bitcoin,ethereum,solana,pax-gold&vs_currencies=usd"
            async with s.get(u, timeout=8) as r:
                d = await r.json()
                return f"BTC: ${d['bitcoin']['usd']:,} | ETH: ${d['ethereum']['usd']:,} | SOL: ${d['solana']['usd']:,} | GOLD: ${d['pax-gold']['usd']:,}"
    except Exception:
        return "Live Market Data Ready"

async def call_ai(session, model, messages):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    try:
        async with session.post(OPENROUTER_URL, headers=headers, json={"model": model, "messages": messages}, timeout=50) as resp:
            data = await resp.json()
            if resp.status == 200 and "choices" in data:
                return f"--- {model} ---\n{data['choices'][0]['message']['content']}\n"
    except Exception:
        pass
    return ""

async def process_consensus(prompt, file_obj):
    live_rates = await get_live_markets()
