"""
Market Price Agent - Chatbot Flask App
Run: python app.py  →  open http://localhost:5001
"""

from flask import Flask, jsonify, request, Response
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from groq_llm import chat as groq_chat
from market_agent import MarketPriceAgent

app   = Flask(__name__)
agent = MarketPriceAgent()
CROPS = ["rice","wheat","maize","soybean","pulses","cotton","sugarcane","groundnut","turmeric","banana"]

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>FertiQ — Market Price Agent</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-950:#0e0b06; --bg-900:#1a1408; --bg-card:rgba(26,20,8,0.72);
    --gold:#d4a017; --gold-lt:#f0c84a; --amber:#b8860b;
    --green:#4a7c4e; --green-lt:#8fbb7a;
    --cream:#f5ead6; --cream-dim:#d9c9a8;
    --border:rgba(212,160,23,0.25);
    --font-d:'Fraunces',Georgia,serif;
    --font-b:'Inter',system-ui,sans-serif;
    --font-m:'IBM Plex Mono',monospace;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{width:100%;height:100%}
  body{font-family:var(--font-b);color:var(--cream);background:var(--bg-950);overflow-x:hidden}

  /* ── Background: grain market / trading floor ── */
  .backdrop{
    position:fixed;inset:0;z-index:0;
    background-image:
      linear-gradient(180deg,rgba(14,11,6,0.45) 0%,rgba(14,11,6,0.68) 50%,rgba(14,11,6,0.94) 100%),
      url('https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?fm=jpg&q=80&w=2400&auto=format&fit=crop');
    background-size:cover;background-position:center;
    animation:drift 45s ease-in-out infinite alternate;
  }
  @keyframes drift{from{transform:scale(1.04) translate(0,0)}to{transform:scale(1.1) translate(-1%,-0.5%)}}
  @media(prefers-reduced-motion:reduce){.backdrop,.ticker-track{animation:none}}

  /* ── Ticker ── */
  .ticker-bar{position:fixed;top:0;left:0;right:0;height:34px;z-index:50;background:var(--bg-900);border-bottom:1px solid var(--border);display:flex;align-items:center;overflow:hidden}
  .ticker-track{display:flex;white-space:nowrap;font-family:var(--font-m);font-size:0.72rem;letter-spacing:0.04em;color:var(--green-lt);animation:scroll-left 34s linear infinite}
  .ticker-track span{padding:0 26px;opacity:0.9}
  .ticker-track span b{color:var(--gold-lt);font-weight:500}
  .ticker-dot{color:var(--gold)}
  @keyframes scroll-left{from{transform:translateX(0)}to{transform:translateX(-50%)}}

  /* ── Layout ── */
  .stage{position:relative;z-index:10;min-height:100vh;padding:34px 20px 20px;display:flex;align-items:center;justify-content:center}
  .chat-panel{width:100%;max-width:460px;height:min(84vh,720px);display:flex;flex-direction:column;
    background:var(--bg-card);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
    border:1px solid var(--border);border-radius:20px;overflow:hidden;
    box-shadow:0 40px 80px rgba(0,0,0,0.6),0 1px 0 rgba(255,255,255,0.03) inset}

  /* ── Header ── */
  .header{padding:18px 22px;background:linear-gradient(135deg,rgba(212,160,23,0.18),rgba(74,124,78,0.1));border-bottom:1px solid var(--border);display:flex;align-items:center;gap:14px}
  .avatar{width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,var(--amber),var(--gold-lt));display:flex;align-items:center;justify-content:center;flex-shrink:0;box-shadow:0 4px 16px rgba(0,0,0,0.4)}
  .avatar svg{width:24px;height:24px}
  .header-text h1{font-family:var(--font-d);font-size:1.08rem;font-weight:600;color:var(--cream);letter-spacing:0.01em}
  .header-text .status{display:flex;align-items:center;gap:6px;font-size:0.72rem;color:var(--green-lt);margin-top:3px}
  .status .dot{width:6px;height:6px;border-radius:50%;background:var(--green-lt);box-shadow:0 0 0 3px rgba(143,187,122,0.2)}

  /* ── Chat ── */
  .chat-area{flex:1;overflow-y:auto;padding:20px 18px;display:flex;flex-direction:column;gap:12px;scrollbar-width:thin;scrollbar-color:rgba(212,160,23,0.3) transparent}
  .chat-area::-webkit-scrollbar{width:6px}
  .chat-area::-webkit-scrollbar-thumb{background:rgba(212,160,23,0.3);border-radius:6px}
  .msg{max-width:88%;animation:rise 0.28s ease}
  @keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
  .msg .label{font-size:0.62rem;font-weight:600;margin-bottom:5px;color:var(--green-lt);text-transform:uppercase;letter-spacing:0.06em}
  .msg.user .label{color:var(--gold-lt);text-align:right}
  .msg.user{align-self:flex-end}
  .bubble{padding:11px 15px;border-radius:14px;font-size:0.87rem;line-height:1.55}
  .msg.bot .bubble{background:rgba(245,234,214,0.06);border:1px solid rgba(245,234,214,0.1);border-bottom-left-radius:4px;color:var(--cream)}
  .msg.user .bubble{background:linear-gradient(135deg,var(--green),#3d6640);border-bottom-right-radius:4px;color:#fff}

  /* ── Cards ── */
  .price-card{background:rgba(212,160,23,0.06);border:1px solid var(--border);border-radius:12px;padding:13px 14px;margin:8px 0}
  .pc-title{font-family:var(--font-d);font-size:0.95rem;font-weight:600;color:var(--gold-lt);margin-bottom:10px;display:block}
  .detail-row{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid rgba(245,234,214,0.07);font-size:0.8rem}
  .detail-row:last-child{border-bottom:none}
  .detail-key{color:var(--cream-dim);opacity:0.8}
  .detail-val{font-family:var(--font-m);color:var(--gold-lt);font-weight:500}
  .trend-up{color:#81c784}.trend-down{color:#e57373}
  .rank-row{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid rgba(245,234,214,0.07);font-size:0.82rem}
  .rank-row:last-child{border-bottom:none}
  .rank-num{font-family:var(--font-m);color:var(--gold);width:22px;font-weight:700}
  .rank-mandi{flex:1}
  .rank-price{font-family:var(--font-m);color:var(--green-lt);font-weight:600}

  /* ── Tags & Buttons ── */
  .tag{display:inline-flex;align-items:center;gap:4px;background:rgba(212,160,23,0.08);color:var(--cream-dim);border:1px solid rgba(212,160,23,0.22);border-radius:20px;padding:3px 10px;font-size:0.68rem;font-family:var(--font-m);margin:2px 4px 2px 0}
  .quick-btns{display:flex;flex-wrap:wrap;gap:7px;padding:12px 16px;background:rgba(0,0,0,0.2);border-top:1px solid var(--border)}
  .quick-btn{background:rgba(245,234,214,0.04);border:1px solid var(--border);color:var(--cream-dim);border-radius:18px;padding:7px 13px;font-size:0.74rem;cursor:pointer;transition:all 0.18s ease;font-family:var(--font-b)}
  .quick-btn:hover{background:var(--green);border-color:var(--green-lt);color:#fff;transform:translateY(-1px)}
  .input-area{display:flex;gap:10px;padding:14px 16px 16px;background:rgba(0,0,0,0.3);border-top:1px solid var(--border)}
  .input-area input{flex:1;background:rgba(245,234,214,0.06);border:1px solid rgba(245,234,214,0.14);border-radius:22px;padding:11px 16px;font-size:0.85rem;font-family:var(--font-b);color:var(--cream);outline:none;transition:border 0.2s}
  .input-area input::placeholder{color:rgba(245,234,214,0.38)}
  .input-area input:focus{border-color:var(--gold);background:rgba(245,234,214,0.1)}
  .input-area button{background:linear-gradient(135deg,var(--amber),var(--gold));color:#0e0b06;border:none;border-radius:22px;padding:11px 20px;font-size:0.85rem;font-weight:700;cursor:pointer;transition:all 0.18s ease}
  .input-area button:hover{filter:brightness(1.1);transform:translateY(-1px)}
  .typing{display:flex;gap:4px;align-items:center;padding:4px 2px}
  .typing span{width:5px;height:5px;background:var(--gold);border-radius:50%;animation:bounce 0.8s infinite}
  .typing span:nth-child(2){animation-delay:0.15s}
  .typing span:nth-child(3){animation-delay:0.3s}
  @keyframes bounce{0%,80%,100%{transform:scale(0)}40%{transform:scale(1)}}
  @media(max-width:520px){.chat-panel{height:min(88vh,720px);border-radius:16px}.stage{padding:44px 10px 10px}}
</style>
</head>
<body>
<div class="ticker-bar"><div class="ticker-track" id="tickerTrack"></div></div>
<div class="backdrop"></div>
<div class="stage">
  <div class="chat-panel">
    <div class="header">
      <div class="avatar">
        <!-- Bar chart / market icon -->
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="3" y="12" width="4" height="9" rx="1" fill="#0e0b06"/>
          <rect x="10" y="7" width="4" height="14" rx="1" fill="#0e0b06"/>
          <rect x="17" y="3" width="4" height="18" rx="1" fill="#0e0b06"/>
          <polyline points="3,10 10,5 17,1" stroke="#0e0b06" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      <div class="header-text">
        <h1>FertiQ Market Price Agent</h1>
        <div class="status"><span class="dot"></span>Mandi prices live · 38 districts</div>
      </div>
    </div>

    <div class="chat-area" id="chatArea"></div>

    <div class="quick-btns">
      <button class="quick-btn" onclick="quickSend('Price of rice')">Rice</button>
      <button class="quick-btn" onclick="quickSend('Price of turmeric')">Turmeric</button>
      <button class="quick-btn" onclick="quickSend('Price of cotton')">Cotton</button>
      <button class="quick-btn" onclick="quickSend('Prices in Thanjavur')">Thanjavur</button>
      <button class="quick-btn" onclick="quickSend('Prices in Coimbatore')">Coimbatore</button>
      <button class="quick-btn" onclick="quickSend('Best time to sell rice')">Selling advice</button>
      <button class="quick-btn" onclick="quickSend('Compare mandis for wheat')">Compare mandis</button>
      <button class="quick-btn" onclick="quickSend('List all districts')">All districts</button>
    </div>

    <div class="input-area">
      <input id="userInput" type="text" placeholder="Ask about crop prices, mandis, predictions..." onkeydown="if(event.key==='Enter')sendMessage()"/>
      <button onclick="sendMessage()">Send</button>
    </div>
  </div>
</div>

<script>
const tickerItems = [
  'RICE <b>Rs.2,555</b> THANJAVUR', 'WHEAT <b>Rs.2,140</b> CHENNAI',
  'TURMERIC <b>Rs.8,200</b> ERODE', 'COTTON <b>Rs.7,000</b> COIMBATORE',
  'GROUNDNUT <b>Rs.5,700</b> VELLORE', 'MARKET <b>OPEN</b>',
  'SUGARCANE <b>Rs.3,400</b> NILGIRIS', 'BANANA <b>Rs.2,400</b> THENI',
];
const track = document.getElementById('tickerTrack');
track.innerHTML = (tickerItems.map(t=>`<span>${t}</span>`).join('<span class="ticker-dot"> | </span>')).repeat(2);

const chatArea  = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');
const CROPS     = ['rice','wheat','maize','soybean','pulses','cotton','sugarcane','groundnut','turmeric','banana'];
const DISTRICTS = ['chennai','kancheepuram','chengalpattu','tiruvallur','vellore','ranipet','tirupattur','tiruvannamalai','villupuram','cuddalore','kallakurichi','salem','namakkal','dharmapuri','krishnagiri','erode','tiruppur','coimbatore','nilgiris','karur','tiruchirappalli','perambalur','ariyalur','thanjavur','tiruvarur','nagapattinam','mayiladuthurai','pudukkottai','sivaganga','ramanathapuram','madurai','dindigul','theni','virudhunagar','tirunelveli','tenkasi','thoothukudi','kanyakumari'];

function addMsg(html, role) {
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  wrap.innerHTML = `<div class="label">${role==='bot'?'Market Agent':'You'}</div><div class="bubble">${html}</div>`;
  chatArea.appendChild(wrap); chatArea.scrollTop = chatArea.scrollHeight;
}
function showTyping() {
  const div = document.createElement('div');
  div.className='msg bot'; div.id='typing';
  div.innerHTML='<div class="bubble typing"><span></span><span></span><span></span></div>';
  chatArea.appendChild(div); chatArea.scrollTop=chatArea.scrollHeight;
}
function removeTyping(){const t=document.getElementById('typing');if(t)t.remove();}
function quickSend(text){userInput.value=text;sendMessage();}

async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;
  userInput.value = '';
  addMsg(text, 'user');
  conversationHistory.push({role:'user', content: text});
  showTyping();
  await new Promise(r=>setTimeout(r,380));
  removeTyping();

  const lower         = text.toLowerCase();
  const foundCrop     = CROPS.find(c=>lower.includes(c));
  const foundDistrict = DISTRICTS.find(d=>lower.includes(d));

  if (foundDistrict && !foundCrop) { await callAPI('/chat',{intent:'district',district:foundDistrict}); return; }
  if (foundDistrict && foundCrop)  { await callAPI('/chat',{intent:'prices',crop:foundCrop,district:foundDistrict}); return; }
  if ((lower.includes('sell')||lower.includes('best time')||lower.includes('advice'))&&foundCrop) { await callAPI('/chat',{intent:'advice',crop:foundCrop}); return; }
  if ((lower.includes('compare')||lower.includes('mandi')||lower.includes('ranking'))&&foundCrop) { await callAPI('/chat',{intent:'compare',crop:foundCrop}); return; }
  if ((lower.includes('predict')||lower.includes('forecast')||lower.includes('future')||lower.includes('next'))&&foundCrop) { await callAPI('/chat',{intent:'predict',crop:foundCrop}); return; }
  if ((lower.includes('price')||lower.includes('rate')||lower.includes('cost')||lower.includes('today'))&&foundCrop) { await callAPI('/chat',{intent:'prices',crop:foundCrop}); return; }
  if (foundCrop) { await callAPI('/chat',{intent:'full',crop:foundCrop}); return; }
  if (lower.includes('district')||lower.includes('all district')) { await callAPI('/chat',{intent:'list_districts'}); return; }
  if (lower.includes('all crop')||lower.includes('available crop')) { addMsg(`Available crops:<br>${CROPS.map(c=>`<span class='tag'>${c}</span>`).join('')}`,'bot'); return; }

  await callAPI('/ai', { messages: conversationHistory });
}

const conversationHistory = [];

async function callAPI(endpoint, data) {
  showTyping();
  try {
    const res  = await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const json = await res.json();
    removeTyping();
    if (endpoint !== '/ai') conversationHistory.push({role:'assistant', content: json.html});
    addMsg(json.html,'bot');
  } catch { removeTyping(); addMsg('Connection failed. Please try again.','bot'); }
}

addMsg(`Welcome. I am your <strong>FertiQ Market Price Agent</strong>.<br><br>
I track mandi prices across all <strong>38 Tamil Nadu districts</strong> for 10 crops — rice, wheat, maize, soybean, pulses, cotton, sugarcane, groundnut, turmeric and banana.<br><br>
Ask me about any crop or district, or use the quick buttons below.`,'bot');
</script>
</body>
</html>"""


def _prices_html(crop, current, district=None):
    title = f"{crop.capitalize()} — {'All Districts' if not district else district}"
    rows  = ""
    for mandi, info in list(current.items())[:15]:
        t = info["trend_percent"]
        arrow = "+" if t > 0 else "-" if t < 0 else ""
        cls   = "trend-up" if t > 0 else "trend-down" if t < 0 else ""
        rows += (f"<div class='detail-row'><span class='detail-key'>{mandi}</span>"
                 f"<span class='detail-val'>Rs.{info['price']:,} <span class='{cls}'>{arrow}{abs(t)}%</span></span></div>")
    if len(current) > 15:
        rows += f"<div class='detail-row'><span class='detail-key' style='opacity:0.5'>...and {len(current)-15} more districts</span></div>"
    return f"<div class='price-card'><span class='pc-title'>{title}</span>{rows}</div>"

def _compare_html(crop, comparison):
    medals = ["1st","2nd","3rd"]
    rows   = ""
    for i, item in enumerate(comparison):
        rows += (f"<div class='rank-row'><span class='rank-num'>{medals[i] if i<3 else f'#{i+1}'}</span>"
                 f"<span class='rank-mandi'>{item['mandi']}</span>"
                 f"<span class='rank-price'>Rs.{item['current_price']:,}</span></div>")
    return f"<div class='price-card'><span class='pc-title'>Mandi Ranking — {crop.capitalize()}</span>{rows}</div>"

def _advice_html(advice):
    return (f"<div class='price-card'><span class='pc-title'>Best Selling Window</span>"
            f"<div class='detail-row'><span class='detail-key'>Recommended Mandi</span><span class='detail-val'>{advice['recommended_mandi']}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Best Date</span><span class='detail-val'>{advice['recommended_date']}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Expected Price</span><span class='detail-val'>Rs.{advice['expected_price']:,}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Tip</span><span class='detail-val'>{advice['message']}</span></div></div>")

def _predict_html(crop, predictions):
    rows = ""
    for mandi, days in list(predictions.items())[:15]:
        first  = days[0]["predicted_price"]
        last   = days[-1]["predicted_price"]
        change = round(((last - first) / first) * 100, 2)
        arrow  = "+" if change > 0 else ""
        cls    = "trend-up" if change > 0 else "trend-down"
        rows  += (f"<div class='detail-row'><span class='detail-key'>{mandi}</span>"
                  f"<span class='detail-val'>Rs.{last:,} in 30d <span class='{cls}'>{arrow}{abs(change)}%</span></span></div>")
    return f"<div class='price-card'><span class='pc-title'>30-Day Prediction — {crop.capitalize()}</span>{rows}</div>"


@app.route("/ai", methods=["POST"])
def ai_chat():
    messages = request.json.get("messages", [])
    return jsonify({"html": groq_chat(messages, agent="market")})

@app.route("/")
def index():
    return Response(HTML, mimetype="text/html")

@app.route("/chat", methods=["POST"])
def chat():
    d      = request.json or {}
    intent = d.get("intent", "full")
    crop   = d.get("crop", "rice").lower()

    if intent == "list_districts":
        tags = "".join(f"<span class='tag'>{x}</span>" for x in agent.list_districts())
        return jsonify({"html": f"<strong>All 38 Tamil Nadu Districts ({len(agent.list_districts())})</strong><br><br>{tags}"})

    if crop not in CROPS:
        return jsonify({"html": f"Crop '{crop}' not found. Available: {', '.join(CROPS)}"})

    if intent == "district":
        district = d.get("district","Thanjavur").title()
        rows = ""
        for c in CROPS:
            try:
                r     = agent.analyze(c, district=district)
                price = list(r["current_prices"].values())[0]["price"]
                trend = list(r["current_prices"].values())[0]["trend_percent"]
                arrow = "+" if trend > 0 else ""
                cls   = "trend-up" if trend > 0 else "trend-down"
                rows += (f"<div class='detail-row'><span class='detail-key'>{c.capitalize()}</span>"
                         f"<span class='detail-val'>Rs.{price:,} <span class='{cls}'>{arrow}{abs(trend)}%</span></span></div>")
            except Exception:
                pass
        return jsonify({"html": f"<div class='price-card'><span class='pc-title'>All Crop Prices — {district}</span>{rows}</div>"})

    data = agent.analyze(crop, district=d.get("district"))

    if intent == "prices":
        html = _prices_html(crop, data["current_prices"], d.get("district"))
    elif intent == "compare":
        html = _compare_html(crop, data["mandi_comparison"])
    elif intent == "advice":
        html = _advice_html(data["selling_advice"])
    elif intent == "predict":
        html = _predict_html(crop, data["predictions"])
    elif intent == "full":
        html = _prices_html(crop, data["current_prices"]) + _compare_html(crop, data["mandi_comparison"]) + _advice_html(data["selling_advice"])
    else:
        html = "Unknown intent."

    return jsonify({"html": html})

if __name__ == "__main__":
    print("Market Price Agent running at http://localhost:5001")
    app.run(debug=True, port=5001)
