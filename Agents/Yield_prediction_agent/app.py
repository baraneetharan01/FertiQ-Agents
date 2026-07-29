"""
Yield Prediction Agent - Chatbot Flask App
Run: python app.py  →  open http://localhost:5003
"""

from flask import Flask, jsonify, request, Response
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from groq_llm import chat as groq_chat
from yield_prediction_agent import YieldPredictionAgent, DISTRICT_FACTORS, CROP_NDVI_DEFAULTS

app   = Flask(__name__)
agent = YieldPredictionAgent()

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>FertiQ — Yield Prediction Agent</title>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">

<style>
  :root {
    --soil-950:#0d1a0f; --soil-900:#122016; --soil-800:#1a2e1d;
    --green-500:#4caf50; --green-300:#a5d6a7; --gold:#f9a825;
    --cream:#e8f5e9; --cream-dim:#a5d6a7;
    --glass-bg:rgba(13,26,15,0.68); --glass-border:rgba(76,175,80,0.22);
    --font-display:'Fraunces',Georgia,serif;
    --font-body:'Inter',system-ui,sans-serif;
    --font-mono:'IBM Plex Mono',monospace;
  }
  * { box-sizing:border-box; margin:0; padding:0; }
  html,body { width:100%; height:100%; }
  body { font-family:var(--font-body); color:var(--cream); background:var(--soil-950); overflow-x:hidden; }

  .ticker-bar { position:fixed; top:0; left:0; right:0; height:34px; z-index:50; background:var(--soil-900); border-bottom:1px solid var(--glass-border); display:flex; align-items:center; overflow:hidden; }
  .ticker-track { display:flex; white-space:nowrap; font-family:var(--font-mono); font-size:0.72rem; color:var(--green-300); animation:scroll-left 36s linear infinite; }
  .ticker-track span { padding:0 28px; opacity:0.9; }
  .ticker-track span b { color:var(--gold); }
  .ticker-dot { color:var(--green-500); }
  @keyframes scroll-left { from{transform:translateX(0)} to{transform:translateX(-50%)} }

  .backdrop { position:fixed; inset:0; z-index:0;
    background-image:linear-gradient(180deg,rgba(13,26,15,0.55) 0%,rgba(13,26,15,0.75) 55%,rgba(7,14,8,0.93) 100%),
      url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?fm=jpg&q=80&w=2400&auto=format&fit=crop');
    background-size:cover; background-position:center;
    animation:drift 40s ease-in-out infinite alternate; }
  @keyframes drift { from{transform:scale(1.04) translate(0,0)} to{transform:scale(1.12) translate(-1%,-1%)} }
  @media (prefers-reduced-motion:reduce) { .backdrop,.ticker-track{animation:none} }

  .stage { position:relative; z-index:10; min-height:100vh; padding:34px 20px 20px; display:flex; align-items:center; justify-content:center; }

  .chat-panel { width:100%; max-width:460px; height:min(84vh,720px); display:flex; flex-direction:column;
    background:var(--glass-bg); backdrop-filter:blur(18px); -webkit-backdrop-filter:blur(18px);
    border:1px solid var(--glass-border); border-radius:20px; overflow:hidden;
    box-shadow:0 40px 80px rgba(0,0,0,0.55); }

  .header { padding:18px 22px; background:linear-gradient(135deg,rgba(76,175,80,0.3),rgba(249,168,37,0.1)); border-bottom:1px solid var(--glass-border); display:flex; align-items:center; gap:14px; }
  .avatar { width:42px; height:42px; border-radius:12px; background:linear-gradient(135deg,#2e7d32,var(--green-500)); display:flex; align-items:center; justify-content:center; flex-shrink:0; box-shadow:0 4px 14px rgba(0,0,0,0.35); }
  .avatar svg { width:22px; height:22px; }
  .header-text h1 { font-family:var(--font-display); font-size:1.08rem; font-weight:600; color:var(--cream); }
  .header-text .status { display:flex; align-items:center; gap:6px; font-size:0.72rem; color:var(--green-300); margin-top:3px; }
  .status .dot { width:6px; height:6px; border-radius:50%; background:var(--green-300); box-shadow:0 0 0 3px rgba(76,175,80,0.18); }

  .chat-area { flex:1; overflow-y:auto; padding:20px 18px; display:flex; flex-direction:column; gap:12px; scrollbar-width:thin; scrollbar-color:rgba(76,175,80,0.3) transparent; }
  .chat-area::-webkit-scrollbar { width:6px; }
  .chat-area::-webkit-scrollbar-thumb { background:rgba(76,175,80,0.3); border-radius:6px; }

  .msg { max-width:88%; animation:rise 0.28s ease; }
  @keyframes rise { from{opacity:0;transform:translateY(6px)} to{opacity:1;transform:translateY(0)} }
  .msg .label { font-size:0.62rem; font-weight:600; margin-bottom:5px; color:var(--green-300); text-transform:uppercase; letter-spacing:0.06em; }
  .msg.user .label { color:var(--gold); text-align:right; }
  .msg.user { align-self:flex-end; }

  .bubble { padding:11px 15px; border-radius:14px; font-size:0.87rem; line-height:1.55; }
  .msg.bot .bubble { background:rgba(232,245,233,0.06); border:1px solid rgba(232,245,233,0.1); border-bottom-left-radius:4px; color:var(--cream); }
  .msg.user .bubble { background:linear-gradient(135deg,#2e7d32,#1b5e20); border-bottom-right-radius:4px; color:#fff; }

  .yield-card { background:rgba(76,175,80,0.07); border:1px solid var(--glass-border); border-radius:12px; padding:13px 14px; margin:8px 0; }
  .yield-card .yc-title { font-family:var(--font-display); font-size:0.95rem; font-weight:600; color:var(--green-300); margin-bottom:10px; }
  .detail-row { display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px solid rgba(232,245,233,0.07); font-size:0.8rem; }
  .detail-row:last-child { border-bottom:none; }
  .detail-key { color:var(--cream-dim); opacity:0.8; }
  .detail-val { font-family:var(--font-mono); color:var(--gold); font-weight:500; }

  .tag { display:inline-flex; align-items:center; gap:4px; background:rgba(76,175,80,0.08); color:var(--cream); border:1px solid rgba(76,175,80,0.2); border-radius:20px; padding:3px 10px; font-size:0.68rem; font-family:var(--font-mono); margin:2px 4px 2px 0; }

  .quick-btns { display:flex; flex-wrap:wrap; gap:7px; padding:12px 16px; background:rgba(0,0,0,0.18); border-top:1px solid var(--glass-border); }
  .quick-btn { background:rgba(232,245,233,0.04); border:1px solid var(--glass-border); color:var(--cream-dim); border-radius:18px; padding:7px 13px; font-size:0.74rem; cursor:pointer; transition:all 0.18s ease; }
  .quick-btn:hover { background:#2e7d32; border-color:var(--green-500); color:#fff; transform:translateY(-1px); }

  .input-area { display:flex; gap:10px; padding:14px 16px 16px; background:rgba(0,0,0,0.28); border-top:1px solid var(--glass-border); }
  .input-area input { flex:1; background:rgba(232,245,233,0.06); border:1px solid rgba(232,245,233,0.14); border-radius:22px; padding:11px 16px; font-size:0.85rem; color:var(--cream); outline:none; transition:border 0.2s; }
  .input-area input::placeholder { color:rgba(232,245,233,0.4); }
  .input-area input:focus { border-color:var(--green-500); }
  .input-area button { background:linear-gradient(135deg,#2e7d32,#1b5e20); color:#fff; border:none; border-radius:22px; padding:11px 20px; font-size:0.85rem; font-weight:600; cursor:pointer; transition:all 0.18s ease; }
  .input-area button:hover { filter:brightness(1.1); transform:translateY(-1px); }

  .typing { display:flex; gap:4px; align-items:center; padding:4px 2px; }
  .typing span { width:5px; height:5px; background:var(--green-500); border-radius:50%; animation:bounce 0.8s infinite; }
  .typing span:nth-child(2) { animation-delay:0.15s; }
  .typing span:nth-child(3) { animation-delay:0.3s; }
  @keyframes bounce { 0%,80%,100%{transform:scale(0)} 40%{transform:scale(1)} }

  @media (max-width:520px) { .chat-panel{height:min(88vh,720px);border-radius:16px;} .stage{padding:44px 10px 10px;} }
</style>
</head>
<body>

<div class="ticker-bar"><div class="ticker-track" id="tickerTrack"></div></div>
<div class="backdrop"></div>

<div class="stage">
  <div class="chat-panel">
    <div class="header">
      <div class="avatar">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M3 21c3-3 5-7 5-11a7 7 0 0 1 14 0c0 4-2 8-5 11" stroke="#e8f5e9" stroke-width="1.6" stroke-linecap="round"/>
          <path d="M12 10c0 4-2 8-5 11" stroke="#e8f5e9" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M12 10c0 4 2 8 5 11" stroke="#e8f5e9" stroke-width="1.4" stroke-linecap="round" opacity="0.6"/>
        </svg>
      </div>
      <div class="header-text">
        <h1>FertiQ Yield Prediction</h1>
        <div class="status"><span class="dot"></span>38 TN districts · NDVI analysis online</div>
      </div>
    </div>

    <div class="chat-area" id="chatArea"></div>

    <div class="quick-btns">
      <button class="quick-btn" onclick="quickSend('Yield of rice in Thanjavur')">Rice – Thanjavur</button>
      <button class="quick-btn" onclick="quickSend('Yield of turmeric in Erode')">Turmeric – Erode</button>
      <button class="quick-btn" onclick="quickSend('Yield of cotton in Coimbatore')">Cotton – Coimbatore</button>
      <button class="quick-btn" onclick="quickSend('Yield of banana in Theni')">Banana – Theni</button>
      <button class="quick-btn" onclick="quickSend('Growth stage of maize')">Growth stage</button>
      <button class="quick-btn" onclick="quickSend('Harvest advice for sugarcane')">Harvest advice</button>
      <button class="quick-btn" onclick="quickSend('List all districts')">All districts</button>
    </div>

    <div class="input-area">
      <input id="userInput" type="text" placeholder="Ask about yield, growth stage, harvest..." onkeydown="if(event.key==='Enter')sendMessage()"/>
      <button onclick="sendMessage()">Send</button>
    </div>
  </div>
</div>

<script>
const tickerItems = [
  'NDVI <b>0.79</b> THANJAVUR','RICE YIELD <b>4.2 t/ha</b>','TURMERIC <b>ERODE</b> PEAK',
  'GROWTH STAGE <b>FLOWERING</b>','CARBON SEQ <b>3.8 t/ha</b>','38 DISTRICTS <b>ONLINE</b>',
  'MAIZE BIOMASS <b>12.1 t/ha</b>','SUGARCANE <b>COIMBATORE</b> HARVEST READY',
];
const track = document.getElementById('tickerTrack');
track.innerHTML = (tickerItems.map(t=>`<span>${t}</span>`).join('<span class="ticker-dot">•</span>')).repeat(2);

const chatArea  = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');

const CROPS     = ['rice','wheat','maize','soybean','pulses','cotton','sugarcane','groundnut','turmeric','banana','tomato','coconut'];
const DISTRICTS = ['chennai','kancheepuram','chengalpattu','tiruvallur','vellore','ranipet','tirupattur','tiruvannamalai','villupuram','cuddalore','kallakurichi','salem','namakkal','dharmapuri','krishnagiri','erode','tiruppur','coimbatore','nilgiris','karur','tiruchirappalli','perambalur','ariyalur','thanjavur','tiruvarur','nagapattinam','mayiladuthurai','pudukkottai','sivaganga','ramanathapuram','madurai','dindigul','theni','virudhunagar','tirunelveli','tenkasi','thoothukudi','kanyakumari'];

function addMsg(html, role) {
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  wrap.innerHTML = `<div class="label">${role==='bot'?'Yield Agent':'You'}</div><div class="bubble">${html}</div>`;
  chatArea.appendChild(wrap); chatArea.scrollTop = chatArea.scrollHeight;
}
function showTyping() {
  const div = document.createElement('div');
  div.className='msg bot'; div.id='typing';
  div.innerHTML='<div class="bubble typing"><span></span><span></span><span></span></div>';
  chatArea.appendChild(div); chatArea.scrollTop=chatArea.scrollHeight;
}
function removeTyping() { const t=document.getElementById('typing'); if(t) t.remove(); }
function quickSend(text) { userInput.value=text; sendMessage(); }

async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;
  userInput.value = '';
  addMsg(text, 'user');
  conversationHistory.push({role:'user', content: text});

  showTyping();
  await new Promise(r => setTimeout(r, 380));
  removeTyping();

  const lower         = text.toLowerCase();
  const foundCrop     = CROPS.find(c => lower.includes(c));
  const foundDistrict = DISTRICTS.find(d => lower.includes(d));

  if (lower.includes('list') && lower.includes('district')) {
    await callAPI('/chat', { intent: 'list_districts' });
    return;
  }
  if (lower.includes('list') && lower.includes('crop')) {
    await callAPI('/chat', { intent: 'list_crops' });
    return;
  }

  if (foundCrop && foundDistrict) {
    await callAPI('/chat', { intent: 'yield', crop: foundCrop, district: foundDistrict });
    return;
  }

  if (foundCrop && (lower.includes('yield') || lower.includes('predict') || lower.includes('harvest') || lower.includes('growth') || lower.includes('biomass') || lower.includes('carbon'))) {
    await callAPI('/chat', { intent: 'yield', crop: foundCrop, district: foundDistrict || null });
    return;
  }

  if (foundDistrict) {
    await callAPI('/chat', { intent: 'district_summary', district: foundDistrict });
    return;
  }

  if (foundCrop) {
    await callAPI('/chat', { intent: 'yield', crop: foundCrop, district: null });
    return;
  }

  await callAPI('/ai', { messages: conversationHistory });
}

const conversationHistory = [];

async function callAPI(endpoint, data) {
  showTyping();
  try {
    const res  = await fetch(endpoint, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data) });
    const json = await res.json();
    removeTyping();
    if (endpoint !== '/ai') conversationHistory.push({role:'assistant', content: json.html});
    addMsg(json.html, 'bot');
  } catch {
    removeTyping();
    addMsg('Connection failed. Please try again.', 'bot');
  }
}

addMsg(`Welcome. I am your <strong>FertiQ Yield Prediction Agent</strong>.<br><br>
I predict crop yield, biomass, carbon sequestration, and harvest timing for all <strong>38 Tamil Nadu districts</strong> across 12 crops using NDVI analysis.<br><br>
Ask me about any crop or district below.`, 'bot');
</script>
</body>
</html>"""


def _yield_card(result: dict) -> str:
    p  = result["prediction"]
    h  = result["harvest"]
    district_str = f" — {result['district'].title()}" if result.get("district") else ""
    rows = (
        f"<div class='detail-row'><span class='detail-key'>Predicted Yield</span><span class='detail-val'>{p['yield']} t/ha</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Biomass</span><span class='detail-val'>{p['biomass']} t/ha</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Adjusted Biomass</span><span class='detail-val'>{p['adjusted_biomass']} t/ha</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Carbon Sequestration</span><span class='detail-val'>{p['carbon']} t/ha</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Growth Stage</span><span class='detail-val'>{result['growth_stage']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>NDVI Trend</span><span class='detail-val'>{result['ndvi_trend']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Current NDVI</span><span class='detail-val'>{result['current_ndvi']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Harvest Status</span><span class='detail-val'>{h['status']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Days to Harvest</span><span class='detail-val'>{h['days_to_harvest']} days</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Soil Factor</span><span class='detail-val'>{result['soil_factor']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Weather Factor</span><span class='detail-val'>{result['weather_factor']}</span></div>"
    )
    return f"<div class='yield-card'><div class='yc-title'>{result['crop_type'].capitalize()} Yield Analysis{district_str}</div>{rows}</div>"


@app.route("/ai", methods=["POST"])
def ai_chat():
    messages = request.json.get("messages", [])
    return jsonify({"html": groq_chat(messages, agent="yield")})


@app.route("/")
def index():
    return Response(HTML, mimetype="text/html")


@app.route("/chat", methods=["POST"])
def chat():
    d        = request.json or {}
    intent   = d.get("intent", "yield")
    crop     = d.get("crop", "rice")
    district = d.get("district")
    if district:
        district = district.title()

    if intent == "yield":
        try:
            result = agent.analyze_by_district(crop, district) if district else agent.analyze(
                crop_type=crop,
                ndvi_series=CROP_NDVI_DEFAULTS.get(crop, CROP_NDVI_DEFAULTS["rice"])["ndvi"],
                soil_factor=0.90, weather_factor=0.90,
                days_after_planting=CROP_NDVI_DEFAULTS.get(crop, CROP_NDVI_DEFAULTS["rice"])["days"],
            )
            html = _yield_card(result)
        except ValueError as e:
            html = f"Error: {e}"

    elif intent == "district_summary":
        df   = DISTRICT_FACTORS.get(district, {})
        rows = (
            f"<div class='detail-row'><span class='detail-key'>District</span><span class='detail-val'>{district}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Soil Factor</span><span class='detail-val'>{df.get('soil', '—')}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Weather Factor</span><span class='detail-val'>{df.get('weather', '—')}</span></div>"
        )
        crops_html = "".join(f"<span class='tag'>🌾 {c}</span>" for c in agent.list_crops())
        html = (f"<div class='yield-card'><div class='yc-title'>{district} — Yield Factors</div>{rows}</div>"
                f"<br>Supported crops for analysis:<br>{crops_html}")

    elif intent == "list_districts":
        tags = "".join(f"<span class='tag'>{d}</span>" for d in agent.list_districts())
        html = f"<strong>All 38 Tamil Nadu Districts</strong><br><br>{tags}"

    elif intent == "list_crops":
        tags = "".join(f"<span class='tag'>{c}</span>" for c in agent.list_crops())
        html = f"<strong>Supported crops ({len(agent.list_crops())})</strong><br><br>{tags}"

    else:
        html = "Unknown intent."

    return jsonify({"html": html})


if __name__ == "__main__":
    print("Yield Prediction Agent running at http://localhost:5003")
    app.run(debug=True, port=5003)
