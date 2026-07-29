"""
Smart Agriculture Advisor - Crop Recommendation Agent
Flask chatbot on port 5000
"""

from flask import Flask, jsonify, request, Response
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from groq_llm import chat as groq_chat
from crop_recommendation_agent import (
    CROP_DB,
    get_crop_details,
    recommend_crops,
    suggest_rotation,
    recommend_by_district,
    get_district_profile,
    list_districts,
)

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Smart Agriculture Advisor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-950:#0c1a0d; --bg-900:#112014; --bg-card:rgba(12,26,13,0.72);
    --leaf:#3a7d44; --leaf-lt:#7ec880; --leaf-dim:#2d6035;
    --gold:#d4a017; --gold-lt:#f0c84a;
    --cream:#edf5ee; --cream-dim:#b8d4bb;
    --border:rgba(58,125,68,0.28);
    --font-d:'Fraunces',Georgia,serif;
    --font-b:'Inter',system-ui,sans-serif;
    --font-m:'IBM Plex Mono',monospace;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{width:100%;height:100%}
  body{font-family:var(--font-b);color:var(--cream);background:var(--bg-950);overflow-x:hidden}

  .backdrop{
    position:fixed;inset:0;z-index:0;
    background-image:
      linear-gradient(180deg,rgba(12,26,13,0.45) 0%,rgba(12,26,13,0.68) 50%,rgba(8,18,9,0.95) 100%),
      url('https://images.unsplash.com/photo-1464226184884-fa280b87c399?fm=jpg&q=80&w=2400&auto=format&fit=crop');
    background-size:cover;background-position:center;
    animation:drift 45s ease-in-out infinite alternate;
  }
  @keyframes drift{from{transform:scale(1.04) translate(0,0)}to{transform:scale(1.1) translate(-1%,-0.5%)}}
  @media(prefers-reduced-motion:reduce){.backdrop,.ticker-track{animation:none}}

  .ticker-bar{position:fixed;top:0;left:0;right:0;height:34px;z-index:50;background:var(--bg-900);border-bottom:1px solid var(--border);display:flex;align-items:center;overflow:hidden}
  .ticker-track{display:flex;white-space:nowrap;font-family:var(--font-m);font-size:0.72rem;letter-spacing:0.04em;color:var(--leaf-lt);animation:scroll-left 36s linear infinite}
  .ticker-track span{padding:0 26px;opacity:0.9}
  .ticker-track span b{color:var(--gold-lt);font-weight:500}
  .ticker-dot{color:var(--leaf)}
  @keyframes scroll-left{from{transform:translateX(0)}to{transform:translateX(-50%)}}

  .stage{position:relative;z-index:10;min-height:100vh;padding:34px 20px 20px;display:flex;align-items:center;justify-content:center}
  .chat-panel{width:100%;max-width:460px;height:min(84vh,720px);display:flex;flex-direction:column;
    background:var(--bg-card);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
    border:1px solid var(--border);border-radius:20px;overflow:hidden;
    box-shadow:0 40px 80px rgba(0,0,0,0.6),0 1px 0 rgba(255,255,255,0.03) inset}

  .header{padding:18px 22px;background:linear-gradient(135deg,rgba(58,125,68,0.28),rgba(212,160,23,0.1));border-bottom:1px solid var(--border);display:flex;align-items:center;gap:14px}
  .avatar{width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,var(--leaf-dim),var(--leaf-lt));display:flex;align-items:center;justify-content:center;flex-shrink:0;box-shadow:0 4px 16px rgba(0,0,0,0.4)}
  .avatar svg{width:24px;height:24px}
  .header-text h1{font-family:var(--font-d);font-size:1.08rem;font-weight:600;color:var(--cream);letter-spacing:0.01em}
  .header-text .status{display:flex;align-items:center;gap:6px;font-size:0.72rem;color:var(--leaf-lt);margin-top:3px}
  .status .dot{width:6px;height:6px;border-radius:50%;background:var(--leaf-lt);box-shadow:0 0 0 3px rgba(126,200,128,0.2)}

  .chat-area{flex:1;overflow-y:auto;padding:20px 18px;display:flex;flex-direction:column;gap:12px;scrollbar-width:thin;scrollbar-color:rgba(58,125,68,0.3) transparent}
  .chat-area::-webkit-scrollbar{width:6px}
  .chat-area::-webkit-scrollbar-thumb{background:rgba(58,125,68,0.3);border-radius:6px}

  .msg{max-width:88%;animation:rise 0.28s ease}
  @keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
  .msg .label{font-size:0.62rem;font-weight:600;margin-bottom:5px;color:var(--leaf-lt);text-transform:uppercase;letter-spacing:0.06em}
  .msg.user .label{color:var(--gold-lt);text-align:right}
  .msg.user{align-self:flex-end}
  .bubble{padding:11px 15px;border-radius:14px;font-size:0.87rem;line-height:1.55}
  .msg.bot .bubble{background:rgba(237,245,238,0.06);border:1px solid rgba(237,245,238,0.1);border-bottom-left-radius:4px;color:var(--cream)}
  .msg.user .bubble{background:linear-gradient(135deg,var(--leaf-dim),#1e4d26);border-bottom-right-radius:4px;color:#fff}

  .rec-card{background:rgba(58,125,68,0.07);border:1px solid var(--border);border-radius:12px;padding:13px 14px;margin:8px 0}
  .rc-top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}
  .rc-rank{font-family:var(--font-m);font-size:0.7rem;color:var(--gold);font-weight:700}
  .rc-name{font-family:var(--font-d);font-size:1rem;font-weight:600;color:var(--cream);text-transform:capitalize}
  .rc-score{font-family:var(--font-m);font-size:0.78rem;color:var(--leaf-lt)}
  .score-bar{background:rgba(255,255,255,0.08);border-radius:10px;height:4px;margin:8px 0 10px;overflow:hidden}
  .score-fill{background:linear-gradient(90deg,var(--leaf-lt),var(--gold-lt));height:100%;transition:width 0.6s ease}

  .detail-row{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid rgba(237,245,238,0.07);font-size:0.8rem}
  .detail-row:last-child{border-bottom:none}
  .detail-key{color:var(--cream-dim);opacity:0.8}
  .detail-val{font-family:var(--font-m);color:var(--gold-lt);font-weight:500;max-width:60%;text-align:right}

  .tag{display:inline-flex;align-items:center;background:rgba(58,125,68,0.1);color:var(--cream-dim);border:1px solid rgba(58,125,68,0.25);border-radius:20px;padding:3px 10px;font-size:0.68rem;font-family:var(--font-m);margin:2px 4px 2px 0}

  .quick-btns{display:flex;flex-wrap:wrap;gap:7px;padding:12px 16px;background:rgba(0,0,0,0.2);border-top:1px solid var(--border)}
  .quick-btn{background:rgba(237,245,238,0.04);border:1px solid var(--border);color:var(--cream-dim);border-radius:18px;padding:7px 13px;font-size:0.74rem;cursor:pointer;transition:all 0.18s ease;font-family:var(--font-b)}
  .quick-btn:hover{background:var(--leaf-dim);border-color:var(--leaf-lt);color:#fff;transform:translateY(-1px)}

  .input-area{display:flex;gap:10px;padding:14px 16px 16px;background:rgba(0,0,0,0.3);border-top:1px solid var(--border)}
  .input-area input{flex:1;background:rgba(237,245,238,0.06);border:1px solid rgba(237,245,238,0.14);border-radius:22px;padding:11px 16px;font-size:0.85rem;font-family:var(--font-b);color:var(--cream);outline:none;transition:border 0.2s}
  .input-area input::placeholder{color:rgba(237,245,238,0.38)}
  .input-area input:focus{border-color:var(--leaf-lt);background:rgba(237,245,238,0.1)}
  .input-area button{background:linear-gradient(135deg,var(--leaf-dim),var(--leaf));color:#fff;border:none;border-radius:22px;padding:11px 20px;font-size:0.85rem;font-weight:700;cursor:pointer;transition:all 0.18s ease}
  .input-area button:hover{filter:brightness(1.1);transform:translateY(-1px)}

  .typing{display:flex;gap:4px;align-items:center;padding:4px 2px}
  .typing span{width:5px;height:5px;background:var(--leaf-lt);border-radius:50%;animation:bounce 0.8s infinite}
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
        <!-- Leaf / plant icon -->
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 22V12" stroke="#edf5ee" stroke-width="1.6" stroke-linecap="round"/>
          <path d="M12 12C12 12 7 10 5 5c4 0 7 2 7 7z" fill="#edf5ee" opacity="0.9"/>
          <path d="M12 12C12 12 17 10 19 5c-4 0-7 2-7 7z" fill="#edf5ee" opacity="0.6"/>
          <path d="M12 17c-2-1-4-3-4-6" stroke="#edf5ee" stroke-width="1.2" stroke-linecap="round" opacity="0.5"/>
        </svg>
      </div>
      <div class="header-text">
        <h1>Smart Agriculture Advisor</h1>
        <div class="status"><span class="dot"></span>38 TN districts · 15 crops · advisory online</div>
      </div>
    </div>

    <div class="chat-area" id="chatArea"></div>

    <div class="quick-btns">
      <button class="quick-btn" onclick="quickSend('Recommend crops for my field')">Recommend crops</button>
      <button class="quick-btn" onclick="quickSend('Best crops for Thanjavur')">Thanjavur crops</button>
      <button class="quick-btn" onclick="quickSend('Best crops for Coimbatore')">Coimbatore crops</button>
      <button class="quick-btn" onclick="quickSend('Crop rotation after rice')">Rotation after rice</button>
      <button class="quick-btn" onclick="quickSend('Details of turmeric')">Turmeric details</button>
      <button class="quick-btn" onclick="quickSend('District profile of Madurai')">District profile</button>
      <button class="quick-btn" onclick="quickSend('List all crops')">All crops</button>
      <button class="quick-btn" onclick="quickSend('List all districts')">All districts</button>
    </div>

    <div class="input-area">
      <input id="userInput" type="text" placeholder="Ask about crops, districts, soil, rotation..." onkeydown="if(event.key==='Enter')sendMessage()"/>
      <button onclick="sendMessage()">Send</button>
    </div>
  </div>
</div>

<script>
const tickerItems = [
  'AVG TEMP <b>28°C</b>','SOIL MOISTURE <b>42%</b>','pH <b>6.5</b>',
  'RAINFALL <b>812mm</b> YTD','NDVI <b>0.71</b>','38 DISTRICTS <b>COVERED</b>',
  '15 CROPS <b>TRACKED</b>','KHARIF SEASON <b>ACTIVE</b>','RABI PLANNING <b>OPEN</b>',
];
const track = document.getElementById('tickerTrack');
track.innerHTML = (tickerItems.map(t=>`<span>${t}</span>`).join('<span class="ticker-dot"> | </span>')).repeat(2);

const chatArea  = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');

const ALL_CROPS = ['rice','wheat','maize','soybean','pulses','cotton','sugarcane','groundnut','turmeric','banana','tomato','onion','chilli','coconut','tapioca'];
const DISTRICTS = ['chennai','kancheepuram','chengalpattu','tiruvallur','vellore','ranipet','tirupattur','tiruvannamalai','villupuram','cuddalore','kallakurichi','salem','namakkal','dharmapuri','krishnagiri','erode','tiruppur','coimbatore','nilgiris','karur','tiruchirappalli','perambalur','ariyalur','thanjavur','tiruvarur','nagapattinam','mayiladuthurai','pudukkottai','sivaganga','ramanathapuram','madurai','dindigul','theni','virudhunagar','tirunelveli','tenkasi','thoothukudi','kanyakumari'];

let state = { step: null, data: {} };
const steps   = ['ph','temperature','rainfall','soil_type','water_availability','previous_crop'];
const prompts = {
  ph:                 'What is your soil pH? (e.g. 6.5 — typical range 5.5 to 8.0)',
  temperature:        'Average temperature in your area (°C)? (e.g. 28)',
  rainfall:           'Annual rainfall (mm)? (e.g. 800)',
  soil_type:          'Soil type? Options: loamy / clay / sandy loam / black soil / alluvial / red soil',
  water_availability: 'Water availability? Options: low / medium / high',
  previous_crop:      'What was the previous crop? (type "none" if first season)',
};

function addMsg(html, role) {
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  wrap.innerHTML = `<div class="label">${role==='bot'?'Advisor':'You'}</div><div class="bubble">${html}</div>`;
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

  // Multi-step field survey flow
  if (state.step) {
    const cur = state.step;
    state.data[cur] = text.toLowerCase() === 'none' ? null : text;
    const idx = steps.indexOf(cur);
    if (idx < steps.length - 1) {
      state.step = steps[idx + 1];
      addMsg(prompts[state.step], 'bot');
    } else {
      state.step = null;
      await callAPI('/recommend', state.data);
      state.data = {};
    }
    return;
  }

  showTyping();
  await new Promise(r => setTimeout(r, 360));
  removeTyping();

  const lower         = text.toLowerCase();
  const foundCrop     = ALL_CROPS.find(c => lower.includes(c));
  const foundDistrict = DISTRICTS.find(d => lower.includes(d));

  // ── Recommend by district ──
  if (foundDistrict && (lower.includes('crop') || lower.includes('grow') || lower.includes('suitable') || lower.includes('best') || lower.includes('recommend') || lower.includes('what'))) {
    await callAPI('/district_crops', { district: foundDistrict }); return;
  }

  // ── General recommend → start survey ──
  if (lower.includes('recommend') || lower.includes('suggest crop') || lower.includes('what crop') || lower.includes('which crop') || lower.includes('what should i grow') || lower.includes('what can i grow')) {
    state.step = steps[0]; state.data = {};
    addMsg("I will analyze your field conditions and recommend the best crops. Let me ask a few quick questions.<br><br>" + prompts[state.step], 'bot');
    return;
  }

  // ── Crop rotation ──
  if (lower.includes('rotation') || lower.includes('after') && foundCrop || lower.includes('next crop') || lower.includes('follow')) {
    const match = lower.match(/after\s+(\w+)/) || lower.match(/rotation\s+(?:for\s+)?(\w+)/) || (foundCrop ? [null, foundCrop] : null);
    if (match) {
      await callAPI('/rotation', { previous_crop: match[1] });
    } else {
      addMsg("Which crop was grown previously? For example: <em>crop rotation after rice</em>", 'bot');
    }
    return;
  }

  // ── District profile ──
  if (lower.includes('profile') || lower.includes('soil of') || lower.includes('climate of') || (lower.includes('about') && foundDistrict && !foundCrop)) {
    if (foundDistrict) {
      await callAPI('/district_profile', { district: foundDistrict });
    } else {
      addMsg("Which district profile would you like? e.g. <em>District profile of Coimbatore</em>", 'bot');
    }
    return;
  }

  // ── Crop details ──
  if (lower.includes('detail') || lower.includes('info') || lower.includes('tell me about') || lower.includes('about') || lower.includes('fertilizer') || lower.includes('pest') || lower.includes('season') || lower.includes('duration') || lower.includes('water need')) {
    if (foundCrop) {
      await callAPI('/details', { crop: foundCrop });
    } else {
      addMsg("Which crop would you like details for?<br>" + ALL_CROPS.map(c=>`<span class='tag'>${c}</span>`).join(''), 'bot');
    }
    return;
  }

  // ── List crops ──
  if (lower.includes('list') && (lower.includes('crop') || lower.includes('all'))) {
    await callAPI('/crops', {}); return;
  }

  // ── List districts ──
  if (lower.includes('list') && lower.includes('district') || lower.includes('all district')) {
    await callAPI('/districts', {}); return;
  }

  // ── Bare crop name → show details ──
  if (foundCrop && !foundDistrict) {
    await callAPI('/details', { crop: foundCrop }); return;
  }

  // ── Bare district name → show crops ──
  if (foundDistrict) {
    await callAPI('/district_crops', { district: foundDistrict }); return;
  }

  // ── Soil / pH / rainfall questions ──
  if (lower.includes('soil') || lower.includes('ph') || lower.includes('rainfall') || lower.includes('temperature') || lower.includes('climate')) {
    addMsg("I can recommend crops based on your soil and climate. Tell me your district (e.g. <em>crops for Erode</em>) or let me run a full field analysis — just say <em>recommend crops</em>.", 'bot');
    return;
  }

  // ── Fallback → Groq AI ──
  await callAPI('/ai', { messages: conversationHistory });
}

const conversationHistory = [];

async function callAPI(endpoint, data) {
  showTyping();
  try {
    const res  = await fetch(endpoint, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data) });
    const json = await res.json();
    removeTyping();
    if (endpoint !== '/ai') {
      conversationHistory.push({role:'assistant', content: json.html});
    }
    addMsg(json.html, 'bot');
  } catch {
    removeTyping(); addMsg('Connection failed. Please try again.', 'bot');
  }
}

addMsg(`Welcome. I am your <strong>Smart Agriculture Advisor</strong>.<br><br>
I cover all <strong>38 Tamil Nadu districts</strong> with soil profiles, 15 crops, seasonal calendars, rotation advice, fertilizer recommendations, and pest information.<br><br>
Select an option below or ask me anything about farming.`, 'bot');
</script>
</body>
</html>"""


def _rec_cards(recs, title):
    ranks = ["1st", "2nd", "3rd"]
    cards = ""
    for i, r in enumerate(recs):
        seasons = ", ".join(r.get("seasons", [])) or "—"
        cards += (
            f"<div class='rec-card'>"
            f"<div class='rc-top'>"
            f"<span class='rc-rank'>{ranks[i] if i < 3 else f'#{i+1}'}</span>"
            f"<span class='rc-name'>{r['crop']}</span>"
            f"<span class='rc-score'>{r['score']}/100</span>"
            f"</div>"
            f"<div class='score-bar'><div class='score-fill' style='width:{r['score']}%'></div></div>"
            f"<div>"
            f"<span class='tag'>{r['duration']} days</span>"
            f"<span class='tag'>{r['water_need']} water</span>"
            f"<span class='tag'>{r['market_demand']} demand</span>"
            f"</div>"
            f"<div style='margin-top:7px;font-size:0.74rem;color:rgba(237,245,238,0.55)'>{seasons}</div>"
            f"</div>"
        )
    return f"<strong>{title}</strong><br>{cards}"


def _detail_rows(info):
    return "".join(
        f"<div class='detail-row'><span class='detail-key'>{k.replace('_',' ').title()}</span>"
        f"<span class='detail-val'>{v}</span></div>"
        for k, v in info.items()
    )


@app.route("/ai", methods=["POST"])
def ai_chat():
    messages = request.json.get("messages", [])
    reply = groq_chat(messages, agent="crop")
    return jsonify({"html": reply})


@app.route("/")
def index():
    return Response(HTML, mimetype="text/html")


@app.route("/recommend", methods=["POST"])
def recommend():
    d = request.json
    try:
        recs = recommend_crops(
            ph=float(d["ph"]),
            temperature=float(d["temperature"]),
            rainfall=float(d["rainfall"]),
            soil_type=d["soil_type"],
            water_availability=d["water_availability"],
            previous_crop=d.get("previous_crop"),
        )
    except (ValueError, KeyError) as e:
        return jsonify({"html": f"Invalid input: {e}. Please try again."})
    if not recs:
        return jsonify({"html": "No matching crops found for the given conditions. Try adjusting your inputs."})
    return jsonify({"html": _rec_cards(recs, "Top recommended crops for your field")})


@app.route("/district_crops", methods=["POST"])
def district_crops():
    district = request.json.get("district", "").title()
    recs = recommend_by_district(district)
    if not recs:
        return jsonify({"html": f"District <em>{district}</em> not found. Try listing all districts."})
    return jsonify({"html": _rec_cards(recs, f"Best crops for {district}")})


@app.route("/district_profile", methods=["POST"])
def district_profile():
    district = request.json.get("district", "").title()
    info = get_district_profile(district)
    if not info:
        return jsonify({"html": f"District <em>{district}</em> not found."})
    rows = _detail_rows(info)
    return jsonify({"html": f"<strong>{district} — Soil &amp; Climate Profile</strong><br><br><div class='rec-card'>{rows}</div>"})


@app.route("/rotation", methods=["POST"])
def rotation():
    prev  = request.json.get("previous_crop", "").lower().strip()
    crops = suggest_rotation(prev)
    if not crops:
        return jsonify({"html": f"No rotation data found for <em>{prev}</em>."})
    tags  = "".join(f"<span class='tag'>{c}</span>" for c in crops)
    return jsonify({"html": f"<strong>Recommended crops to grow after <em>{prev}</em>:</strong><br><br>{tags}<br><br><span style='font-size:0.78rem;opacity:0.65'>Rotating crops improves soil health, breaks pest cycles, and maintains nutrient balance.</span>"})


@app.route("/details", methods=["POST"])
def details():
    crop = request.json.get("crop", "").lower().strip()
    info = get_crop_details(crop)
    if not info:
        return jsonify({"html": f"Crop <em>{crop}</em> not found. Available: {', '.join(CROP_DB.keys())}"})
    rows = _detail_rows(info)
    return jsonify({"html": f"<strong>{crop.capitalize()} — Agronomic Profile</strong><br><br><div class='rec-card'>{rows}</div>"})


@app.route("/crops", methods=["POST"])
def list_crops_route():
    tags = "".join(f"<span class='tag'>{c}</span>" for c in CROP_DB)
    return jsonify({"html": f"<strong>Available crops ({len(CROP_DB)})</strong><br><br>{tags}"})


@app.route("/districts", methods=["POST"])
def list_districts_route():
    all_d = list_districts()
    tags  = "".join(f"<span class='tag'>{d}</span>" for d in all_d)
    return jsonify({"html": f"<strong>All 38 Tamil Nadu Districts</strong><br><br>{tags}"})


if __name__ == "__main__":
    print("Smart Agriculture Advisor running at http://localhost:5000")
    app.run(debug=True, port=5000)
