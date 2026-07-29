"""
Weather Agent - Chatbot Flask App
Run: python app.py  →  open http://localhost:5002
"""

from flask import Flask, jsonify, request, Response
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from groq_llm import chat as groq_chat
from weather_agent import WeatherAgent, DISTRICT_FLOOD_FACTORS

app   = Flask(__name__)
agent = WeatherAgent(api_key=None)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>FertiQ — Weather Agent</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-950:#050d18; --bg-900:#081525; --bg-card:rgba(5,13,24,0.72);
    --sky:#1e90ff; --sky-lt:#7ec8f8; --sky-dim:#4a90d9;
    --teal:#00bcd4; --teal-lt:#80deea;
    --cream:#e8f4fd; --cream-dim:#b0cfe8;
    --border:rgba(30,144,255,0.25);
    --font-d:'Fraunces',Georgia,serif;
    --font-b:'Inter',system-ui,sans-serif;
    --font-m:'IBM Plex Mono',monospace;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{width:100%;height:100%}
  body{font-family:var(--font-b);color:var(--cream);background:var(--bg-950);overflow-x:hidden}

  /* ── Background: dramatic sky / storm clouds over farmland ── */
  .backdrop{
    position:fixed;inset:0;z-index:0;
    background-image:
      linear-gradient(180deg,rgba(5,13,24,0.4) 0%,rgba(5,13,24,0.65) 50%,rgba(5,13,24,0.95) 100%),
      url('https://images.unsplash.com/photo-1504701954957-2010ec3bcec1?fm=jpg&q=80&w=2400&auto=format&fit=crop');
    background-size:cover;background-position:center top;
    animation:drift 50s ease-in-out infinite alternate;
  }
  @keyframes drift{from{transform:scale(1.04) translate(0,0)}to{transform:scale(1.1) translate(-1%,-1%)}}
  @media(prefers-reduced-motion:reduce){.backdrop,.ticker-track{animation:none}}

  /* ── Ticker ── */
  .ticker-bar{position:fixed;top:0;left:0;right:0;height:34px;z-index:50;background:var(--bg-900);border-bottom:1px solid var(--border);display:flex;align-items:center;overflow:hidden}
  .ticker-track{display:flex;white-space:nowrap;font-family:var(--font-m);font-size:0.72rem;letter-spacing:0.04em;color:var(--sky-lt);animation:scroll-left 34s linear infinite}
  .ticker-track span{padding:0 26px;opacity:0.9}
  .ticker-track span b{color:var(--teal-lt);font-weight:500}
  .ticker-dot{color:var(--sky)}
  @keyframes scroll-left{from{transform:translateX(0)}to{transform:translateX(-50%)}}

  /* ── Layout ── */
  .stage{position:relative;z-index:10;min-height:100vh;padding:34px 20px 20px;display:flex;align-items:center;justify-content:center}
  .chat-panel{width:100%;max-width:460px;height:min(84vh,720px);display:flex;flex-direction:column;
    background:var(--bg-card);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
    border:1px solid var(--border);border-radius:20px;overflow:hidden;
    box-shadow:0 40px 80px rgba(0,0,0,0.65),0 1px 0 rgba(255,255,255,0.03) inset}

  /* ── Header ── */
  .header{padding:18px 22px;background:linear-gradient(135deg,rgba(30,144,255,0.2),rgba(0,188,212,0.1));border-bottom:1px solid var(--border);display:flex;align-items:center;gap:14px}
  .avatar{width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,#0d47a1,var(--sky));display:flex;align-items:center;justify-content:center;flex-shrink:0;box-shadow:0 4px 16px rgba(0,0,0,0.4)}
  .avatar svg{width:24px;height:24px}
  .header-text h1{font-family:var(--font-d);font-size:1.08rem;font-weight:600;color:var(--cream);letter-spacing:0.01em}
  .header-text .status{display:flex;align-items:center;gap:6px;font-size:0.72rem;color:var(--sky-lt);margin-top:3px}
  .status .dot{width:6px;height:6px;border-radius:50%;background:var(--sky-lt);box-shadow:0 0 0 3px rgba(126,200,248,0.2)}

  /* ── Chat ── */
  .chat-area{flex:1;overflow-y:auto;padding:20px 18px;display:flex;flex-direction:column;gap:12px;scrollbar-width:thin;scrollbar-color:rgba(30,144,255,0.3) transparent}
  .chat-area::-webkit-scrollbar{width:6px}
  .chat-area::-webkit-scrollbar-thumb{background:rgba(30,144,255,0.3);border-radius:6px}
  .msg{max-width:88%;animation:rise 0.28s ease}
  @keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
  .msg .label{font-size:0.62rem;font-weight:600;margin-bottom:5px;color:var(--sky-lt);text-transform:uppercase;letter-spacing:0.06em}
  .msg.user .label{color:var(--teal-lt);text-align:right}
  .msg.user{align-self:flex-end}
  .bubble{padding:11px 15px;border-radius:14px;font-size:0.87rem;line-height:1.55}
  .msg.bot .bubble{background:rgba(232,244,253,0.06);border:1px solid rgba(232,244,253,0.1);border-bottom-left-radius:4px;color:var(--cream)}
  .msg.user .bubble{background:linear-gradient(135deg,#0d47a1,#1565c0);border-bottom-right-radius:4px;color:#fff}

  /* ── Cards ── */
  .weather-card{background:rgba(30,144,255,0.07);border:1px solid var(--border);border-radius:12px;padding:13px 14px;margin:8px 0}
  .wc-title{font-family:var(--font-d);font-size:0.95rem;font-weight:600;color:var(--sky-lt);margin-bottom:10px;display:block}
  .detail-row{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid rgba(232,244,253,0.07);font-size:0.8rem}
  .detail-row:last-child{border-bottom:none}
  .detail-key{color:var(--cream-dim);opacity:0.8}
  .detail-val{font-family:var(--font-m);color:var(--sky-lt);font-weight:500}
  .alert-pill{display:inline-flex;align-items:center;gap:5px;padding:4px 11px;border-radius:20px;font-size:0.72rem;font-family:var(--font-m);margin:3px 4px 3px 0}
  .alert-pill.warn{background:rgba(255,152,0,0.12);border:1px solid rgba(255,152,0,0.3);color:#ffb74d}
  .alert-pill.safe{background:rgba(0,188,212,0.1);border:1px solid rgba(0,188,212,0.25);color:var(--teal-lt)}

  /* ── Tags & Buttons ── */
  .tag{display:inline-flex;align-items:center;gap:4px;background:rgba(30,144,255,0.08);color:var(--cream-dim);border:1px solid rgba(30,144,255,0.22);border-radius:20px;padding:3px 10px;font-size:0.68rem;font-family:var(--font-m);margin:2px 4px 2px 0}
  .quick-btns{display:flex;flex-wrap:wrap;gap:7px;padding:12px 16px;background:rgba(0,0,0,0.2);border-top:1px solid var(--border)}
  .quick-btn{background:rgba(232,244,253,0.04);border:1px solid var(--border);color:var(--cream-dim);border-radius:18px;padding:7px 13px;font-size:0.74rem;cursor:pointer;transition:all 0.18s ease;font-family:var(--font-b)}
  .quick-btn:hover{background:#0d47a1;border-color:var(--sky);color:#fff;transform:translateY(-1px)}
  .input-area{display:flex;gap:10px;padding:14px 16px 16px;background:rgba(0,0,0,0.3);border-top:1px solid var(--border)}
  .input-area input{flex:1;background:rgba(232,244,253,0.06);border:1px solid rgba(232,244,253,0.14);border-radius:22px;padding:11px 16px;font-size:0.85rem;font-family:var(--font-b);color:var(--cream);outline:none;transition:border 0.2s}
  .input-area input::placeholder{color:rgba(232,244,253,0.38)}
  .input-area input:focus{border-color:var(--sky);background:rgba(232,244,253,0.1)}
  .input-area button{background:linear-gradient(135deg,#0d47a1,var(--sky));color:#fff;border:none;border-radius:22px;padding:11px 20px;font-size:0.85rem;font-weight:700;cursor:pointer;transition:all 0.18s ease}
  .input-area button:hover{filter:brightness(1.1);transform:translateY(-1px)}
  .typing{display:flex;gap:4px;align-items:center;padding:4px 2px}
  .typing span{width:5px;height:5px;background:var(--sky);border-radius:50%;animation:bounce 0.8s infinite}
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
        <!-- Cloud + sun weather icon -->
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="12" cy="8" r="3" fill="#fff" opacity="0.9"/>
          <line x1="12" y1="2" x2="12" y2="4" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="12" y1="12" x2="12" y2="14" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="6" y1="8" x2="4" y2="8" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="20" y1="8" x2="18" y2="8" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="7.8" y1="4.8" x2="6.4" y2="3.4" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="17.6" y1="4.8" x2="19" y2="3.4" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>
          <path d="M6 19a4 4 0 0 1 0-8h1a5 5 0 0 1 9.9 1H18a3 3 0 0 1 0 6H6z" fill="#fff" opacity="0.85"/>
        </svg>
      </div>
      <div class="header-text">
        <h1>Smart Agriculture Weather Agent</h1>
        <div class="status"><span class="dot"></span>Live weather advisory · 38 districts</div>
      </div>
    </div>

    <div class="chat-area" id="chatArea"></div>

    <div class="quick-btns">
      <button class="quick-btn" onclick="quickSend('Weather in Chennai')">Chennai</button>
      <button class="quick-btn" onclick="quickSend('Weather in Coimbatore')">Coimbatore</button>
      <button class="quick-btn" onclick="quickSend('Weather in Thanjavur')">Thanjavur</button>
      <button class="quick-btn" onclick="quickSend('Weather in Madurai')">Madurai</button>
      <button class="quick-btn" onclick="quickSend('Weather in Nilgiris')">Nilgiris</button>
      <button class="quick-btn" onclick="quickSend('Irrigation advice')">Irrigation</button>
      <button class="quick-btn" onclick="quickSend('Weather alerts')">Alerts</button>
      <button class="quick-btn" onclick="quickSend('Rain prediction Chennai')">Rain prediction</button>
      <button class="quick-btn" onclick="quickSend('Flood risk Nagapattinam')">Flood – Nagapattinam</button>
      <button class="quick-btn" onclick="quickSend('Flood risk Thanjavur')">Flood – Thanjavur</button>
      <button class="quick-btn" onclick="quickSend('List all districts')">All districts</button>
    </div>

    <div class="input-area">
      <input id="userInput" type="text" placeholder="Ask about weather, irrigation, alerts..." onkeydown="if(event.key==='Enter')sendMessage()"/>
      <button onclick="sendMessage()">Send</button>
    </div>
  </div>
</div>

<script>
const tickerItems = [
  'CHENNAI <b>32.1°C</b> PARTLY CLOUDY','NILGIRIS <b>18.2°C</b> MISTY',
  'THANJAVUR HUMIDITY <b>70%</b>','KANYAKUMARI WIND <b>5.8 m/s</b>',
  'COIMBATORE <b>PLEASANT</b>','NAGAPATTINAM <b>COASTAL HUMID</b>',
  'RAINFALL FORECAST <b>34mm</b>','ET <b>16.6 mm/day</b>',
];
const track = document.getElementById('tickerTrack');
track.innerHTML = (tickerItems.map(t=>`<span>${t}</span>`).join('<span class="ticker-dot"> | </span>')).repeat(2);

const chatArea  = document.getElementById('chatArea');
const userInput = document.getElementById('userInput');
const DISTRICTS = ['chennai','kancheepuram','chengalpattu','tiruvallur','vellore','ranipet','tirupattur','tiruvannamalai','villupuram','cuddalore','kallakurichi','salem','namakkal','dharmapuri','krishnagiri','erode','tiruppur','coimbatore','nilgiris','karur','tiruchirappalli','perambalur','ariyalur','thanjavur','tiruvarur','nagapattinam','mayiladuthurai','pudukkottai','sivaganga','ramanathapuram','madurai','dindigul','theni','virudhunagar','tirunelveli','tenkasi','thoothukudi','kanyakumari'];

let state = {step:null, data:{}};
const steps   = ['city','crop_stage','soil_moisture'];
const prompts = {
  city:          'Which district? (e.g. Thanjavur, Coimbatore, Madurai)',
  crop_stage:    'Crop stage? (Seedling / Vegetative / Flowering / Fruiting / Harvest)',
  soil_moisture: 'Current soil moisture %? (e.g. 40)',
};

function addMsg(html, role) {
  const wrap = document.createElement('div');
  wrap.className = `msg ${role}`;
  wrap.innerHTML = `<div class="label">${role==='bot'?'Weather Agent':'You'}</div><div class="bubble">${html}</div>`;
  chatArea.appendChild(wrap); chatArea.scrollTop=chatArea.scrollHeight;
}
function showTyping(){
  const div=document.createElement('div');
  div.className='msg bot';div.id='typing';
  div.innerHTML='<div class="bubble typing"><span></span><span></span><span></span></div>';
  chatArea.appendChild(div);chatArea.scrollTop=chatArea.scrollHeight;
}
function removeTyping(){const t=document.getElementById('typing');if(t)t.remove();}
function quickSend(text){userInput.value=text;sendMessage();}

async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;
  userInput.value = '';
  addMsg(text,'user');
  conversationHistory.push({role:'user', content: text});

  if (state.step) {
    const cur = state.step;
    state.data[cur] = text;
    const idx = steps.indexOf(cur);
    if (idx < steps.length-1) {
      state.step = steps[idx+1];
      addMsg(prompts[state.step],'bot');
    } else {
      state.step = null;
      await callAPI('/chat',{intent:'full_analysis',...state.data});
      state.data = {};
    }
    return;
  }

  showTyping();
  await new Promise(r=>setTimeout(r,380));
  removeTyping();

  const lower     = text.toLowerCase();
  const foundCity = DISTRICTS.find(c=>lower.includes(c));

  if (lower.includes('list')||lower.includes('all district')) {
    await callAPI('/chat',{intent:'list_districts'}); return;
  }
  if (lower.includes('flood')||lower.includes('inundation')||lower.includes('waterlog')) {
    if (foundCity) { await callAPI('/chat',{intent:'flood',city:foundCity}); }
    else { addMsg("Which district? e.g. <em>Flood risk in Nagapattinam</em>",'bot'); }
    return;
  }
  if ((lower.includes('rain')||lower.includes('rainfall')||lower.includes('precipitation')||lower.includes('downpour'))&&(lower.includes('predict')||lower.includes('forecast')||lower.includes('chance')||lower.includes('probability')||lower.includes('expect')||lower.includes('how much')||lower.includes('will it'))) {
    if (foundCity) { await callAPI('/chat',{intent:'rain',city:foundCity}); }
    else { addMsg("Which district? e.g. <em>Rain prediction for Thanjavur</em>",'bot'); }
    return;
  }
  if (lower.includes('full')||lower.includes('complete')||lower.includes('analysis')) {
    state.step=steps[0]; state.data={};
    addMsg('Let me run a full weather analysis. A few quick questions.<br><br>'+prompts[state.step],'bot'); return;
  }
  if (lower.includes('irrigation')||lower.includes('irrigat')) {
    if (foundCity) { await callAPI('/chat',{intent:'irrigation',city:foundCity}); }
    else { state.step='city'; state.data={_intent:'irrigation'}; addMsg(prompts['city'],'bot'); }
    return;
  }
  if (lower.includes('alert')||lower.includes('warning')||lower.includes('extreme')) {
    if (foundCity) { await callAPI('/chat',{intent:'alerts',city:foundCity}); }
    else { state.step='city'; state.data={_intent:'alerts'}; addMsg(prompts['city'],'bot'); }
    return;
  }
  if (lower.includes('forecast')||lower.includes('next week')||lower.includes('7 day')||lower.includes('7-day')) {
    if (foundCity) { await callAPI('/chat',{intent:'forecast',city:foundCity}); }
    else { state.step='city'; state.data={_intent:'forecast'}; addMsg(prompts['city'],'bot'); }
    return;
  }
  if (foundCity||lower.includes('weather')||lower.includes('temperature')||lower.includes('temp')||lower.includes('humid')) {
    await callAPI('/chat',{intent:'current',city:foundCity||'Chennai'}); return;
  }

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

addMsg(`Welcome. I am your <strong>Smart Agriculture Weather Agent</strong>.<br><br>
I provide weather data, irrigation advice, and extreme weather alerts for all <strong>38 Tamil Nadu districts</strong>.<br><br>
Pick a district below or ask me anything about the weather.`,'bot');
</script>
</body>
</html>"""


def _get_data(city):
    return agent.analyze(city=city)

def _weather_card(city, cw):
    rain_now = f"{cw['rain_intensity']} mm/hr" if cw.get('rain_intensity', 0) > 0 else "None"
    return (f"<div class='weather-card'><span class='wc-title'>Current Weather \u2014 {city.title()}</span>"
            f"<div class='detail-row'><span class='detail-key'>Temperature</span><span class='detail-val'>{cw['temperature']}\u00b0C (Feels {cw.get('feels_like', cw['temperature'])}\u00b0C)</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Condition</span><span class='detail-val'>{cw['description']}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Rain Right Now</span><span class='detail-val'>{rain_now}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Rain Probability</span><span class='detail-val'>{cw.get('precip_prob', 0)}%</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Humidity</span><span class='detail-val'>{cw['humidity']}%</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Wind Speed</span><span class='detail-val'>{cw['wind_speed']} m/s (Gust {cw.get('wind_gust', cw['wind_speed'])} m/s)</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Pressure</span><span class='detail-val'>{cw['pressure']} hPa</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Visibility</span><span class='detail-val'>{cw.get('visibility', '--')} km</span></div>"
            f"<div class='detail-row'><span class='detail-key'>UV Index</span><span class='detail-val'>{cw.get('uv_index', '--')}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Cloud Cover</span><span class='detail-val'>{cw.get('cloud_cover', '--')}%</span></div></div>")

def _irrigation_card(ir):
    return (f"<div class='weather-card'><span class='wc-title'>Irrigation Advice</span>"
            f"<div class='detail-row'><span class='detail-key'>Recommendation</span><span class='detail-val'>{ir['recommendation']}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Crop Stage</span><span class='detail-val'>{ir['crop_stage']}</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Soil Moisture</span><span class='detail-val'>{ir['soil_moisture']}%</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Evapotranspiration</span><span class='detail-val'>{ir['estimated_evapotranspiration_mm_day']} mm/day</span></div>"
            f"<div class='detail-row'><span class='detail-key'>Expected Rain</span><span class='detail-val'>{ir['expected_rain_mm']} mm</span></div></div>")

def _forecast_html(forecast):
    rows = "".join(
        f"<div class='detail-row'><span class='detail-key'>{f['datetime']}</span>"
        f"<span class='detail-val'>{f['temp_min']}\u2013{f['temp_max']}\u00b0C \u00b7 🌧 {f['rain']}mm ({f['precip_prob']}%) \u00b7 {f['description']}</span></div>"
        for f in forecast)
    return f"<div class='weather-card'><span class='wc-title'>7-Day Forecast</span>{rows}</div>"

def _alerts_html(alerts):
    pills = "".join(
        f"<span class='alert-pill {'safe' if 'no extreme' in a.lower() else 'warn'}'>{a}</span>"
        for a in alerts)
    return f"<strong>Weather Alerts</strong><br><br>{pills}"


def _rain_html(r):
    daily_rows = "".join(
        f"<div class='detail-row'><span class='detail-key'>{d['day']}</span>"
        f"<span class='detail-val'>{d['probability']}% \u00b7 {d['expected_mm']}mm \u00b7 {d['intensity']} \u00b7 {d['description']}</span></div>"
        for d in r["daily_forecast"]
    )
    rain_now = f"{r['current_rain_intensity']} mm/hr" if r.get('current_rain_intensity', 0) > 0 else "None currently"
    return (
        f"<div class='weather-card'><span class='wc-title'>\U0001f327 Rain Prediction \u2014 {r['city']}</span>"
        f"<div class='detail-row'><span class='detail-key'>Rain Right Now</span><span class='detail-val'>{rain_now}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Current Condition</span><span class='detail-val'>{r['current_condition']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Current Rain Probability</span><span class='detail-val'>{r['current_precip_prob']}%</span></div>"
        f"<div class='detail-row'><span class='detail-key'>7-Day Avg Rain Probability</span><span class='detail-val'>{r['overall_rain_probability']}%</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Total Expected (7 days)</span><span class='detail-val'>{r['total_expected_mm']} mm</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Rainy Days in 7</span><span class='detail-val'>{r['rainy_days_in_7']} days</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Peak Rain Day</span><span class='detail-val'>{r['peak_rain_day']} ({r['peak_rain_mm']} mm)</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Annual Avg Rainfall</span><span class='detail-val'>{r['annual_rainfall_mm']} mm/yr</span></div>"
        f"</div>"
        f"<div class='weather-card'><span class='wc-title'>Daily Breakdown</span>{daily_rows}</div>"
    )


def _flood_html(f):
    color_map = {"danger": "#ef5350", "warning": "#ffa726", "caution": "#ffee58", "safe": "#66bb6a"}
    bar_color = color_map.get(f["risk_color"], "#66bb6a")
    pct       = f["flood_risk_pct"]
    factors   = "".join(f"<div class='detail-row'><span class='detail-key' style='color:#ffb74d'>\u26a0 {c}</span></div>" for c in f["contributing_factors"])
    rain_now  = f"{f['current_rain_intensity']} mm/hr" if f.get('current_rain_intensity', 0) > 0 else "None"
    return (
        f"<div class='weather-card'><span class='wc-title'>\U0001f30a Flood Risk \u2014 {f['city']}</span>"
        f"<div style='margin:10px 0 6px'>"
        f"  <div style='display:flex;justify-content:space-between;font-size:0.78rem;margin-bottom:5px'>"
        f"    <span style='color:var(--cream-dim)'>Flood Risk Score</span>"
        f"    <span style='font-family:var(--font-m);color:{bar_color};font-weight:700'>{pct}% \u2014 {f['risk_level']}</span>"
        f"  </div>"
        f"  <div style='background:rgba(255,255,255,0.08);border-radius:10px;height:8px;overflow:hidden'>"
        f"    <div style='width:{pct}%;height:100%;background:{bar_color};border-radius:10px'></div>"
        f"  </div>"
        f"</div>"
        f"<div class='detail-row'><span class='detail-key'>Current Condition</span><span class='detail-val'>{f['current_condition']}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Rain Right Now</span><span class='detail-val'>{rain_now}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Current Rain Probability</span><span class='detail-val'>{f['current_precip_prob']}%</span></div>"
        f"<div class='detail-row'><span class='detail-key'>7-Day Forecast Rain</span><span class='detail-val'>{f['forecast_rain_7d_mm']} mm</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Soil Moisture</span><span class='detail-val'>{f['soil_moisture_pct']}%</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Coastal Location</span><span class='detail-val'>{'Yes' if f['coastal'] else 'No'}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>River Proximity</span><span class='detail-val'>{'Yes' if f['river_proximity'] else 'No'}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Elevation</span><span class='detail-val'>{f['elevation'].title()}</span></div>"
        f"<div class='detail-row'><span class='detail-key'>Flood History</span><span class='detail-val'>{f['flood_history'].title()}</span></div>"
        f"</div>"
        f"<div class='weather-card'><span class='wc-title'>Contributing Factors</span>{factors}</div>"
        f"<div class='weather-card'><span class='wc-title'>Crop Impact</span>"
        f"<div style='font-size:0.82rem;color:var(--cream);line-height:1.5'>{f['crop_impact']}</div></div>"
    )


@app.route("/ai", methods=["POST"])
def ai_chat():
    messages = request.json.get("messages", [])
    return jsonify({"html": groq_chat(messages, agent="weather")})

@app.route("/")
def index():
    return Response(HTML, mimetype="text/html")

@app.route("/chat", methods=["POST"])
def chat():
    d      = request.json or {}
    intent = d.get("intent","current")
    city   = d.get("city","Chennai").title()

    if intent == "list_districts":
        tags = "".join(f"<span class='tag'>{x}</span>" for x in agent.list_districts())
        return jsonify({"html": f"<strong>All 38 Tamil Nadu Districts</strong><br><br>{tags}<br><br>Ask about any district, e.g. <em>'Weather in Nilgiris'</em>"})

    if intent == "rain":
        return jsonify({"html": _rain_html(agent.predict_rainfall(city))})

    if intent == "flood":
        return jsonify({"html": _flood_html(agent.predict_flood_risk(city))})

    data = _get_data(city)
    cw, ir, fc, al = data["current_weather"], data["irrigation_advice"], data["forecast"], data["alerts"]

    if intent == "current":
        di   = data.get("district_info", {})
        html = (_weather_card(city, cw)
                + f"<div class='weather-card'><span class='wc-title'>District Info</span>"
                  f"<div class='detail-row'><span class='detail-key'>Annual Rainfall</span><span class='detail-val'>{di.get('annual_rainfall_mm','--')} mm</span></div>"
                  f"<div class='detail-row'><span class='detail-key'>Typical Crop Stage</span><span class='detail-val'>{di.get('typical_crop_stage','--')}</span></div></div>")
    elif intent == "irrigation":
        html = _irrigation_card(ir)
    elif intent == "forecast":
        html = _forecast_html(fc)
    elif intent == "alerts":
        html = _alerts_html(al)
    elif intent == "full_analysis":
        crop_stage    = d.get("crop_stage", ir["crop_stage"])
        soil_moisture = float(d.get("soil_moisture", ir["soil_moisture"]))
        data2 = agent.analyze(city=city, crop_stage=crop_stage, soil_moisture=soil_moisture)
        html  = (_weather_card(city, data2["current_weather"])
                 + _irrigation_card(data2["irrigation_advice"])
                 + _forecast_html(data2["forecast"])
                 + "<br>" + _alerts_html(data2["alerts"]))
    else:
        html = "Unknown intent."

    return jsonify({"html": html})

if __name__ == "__main__":
    print("Weather Agent running at http://localhost:5002")
    app.run(debug=True, port=5002)
