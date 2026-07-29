/* ═══════════════════════════════════════════════════════════
   app.js  —  FertiQ Market Agent Frontend
   ═══════════════════════════════════════════════════════════ */

/* ── 1. Mock Data Engine (mirrors market_agent.py) ────────── */
const DB = {
  Chennai: {
    rice:    [2350,2360,2370,2380,2390,2405,2415,2420,2435,2450],
    wheat:   [2050,2065,2070,2085,2090,2105,2115,2120,2130,2140],
    maize:   [1820,1815,1830,1840,1845,1855,1865,1870,1880,1890],
    soybean: [4150,4160,4170,4185,4200,4215,4230,4245,4260,4275],
    pulses:  [6120,6140,6160,6185,6200,6225,6240,6260,6280,6300],
  },
  Tanjavur: {
    rice:    [2440,2455,2470,2485,2490,2505,2520,2530,2540,2555],
    wheat:   [1990,2000,2010,2020,2035,2050,2060,2070,2085,2100],
    maize:   [1760,1775,1785,1800,1815,1820,1830,1845,1860,1870],
    soybean: [4210,4225,4240,4255,4270,4280,4295,4310,4325,4340],
    pulses:  [6200,6215,6230,6250,6270,6290,6310,6325,6340,6360],
  },
  Trichy: {
    rice:    [2390,2405,2415,2430,2440,2450,2460,2475,2485,2500],
    wheat:   [2015,2025,2035,2045,2060,2070,2080,2095,2110,2120],
    maize:   [1800,1810,1820,1835,1845,1855,1865,1880,1890,1900],
    soybean: [4190,4205,4220,4235,4250,4265,4280,4295,4310,4320],
    pulses:  [6160,6175,6190,6205,6225,6240,6260,6275,6295,6315],
  },
};

function avgGrowth(arr) {
  let sum = 0;
  for (let i = 1; i < arr.length; i++) sum += arr[i] - arr[i - 1];
  return sum / (arr.length - 1);
}

function dateStr(daysAhead) {
  const d = new Date();
  d.setDate(d.getDate() + daysAhead);
  return d.toISOString().slice(0, 10);
}

function analyze(crop) {
  crop = crop.toLowerCase();

  // current prices
  const currentPrices = {};
  for (const [mandi, crops] of Object.entries(DB)) {
    const h = crops[crop];
    const trend = ((h[h.length - 1] - h[h.length - 2]) / h[h.length - 2]) * 100;
    currentPrices[mandi] = { price: h[h.length - 1], trend_percent: +trend.toFixed(2) };
  }

  // predictions (30 days)
  const predictions = {};
  for (const [mandi, crops] of Object.entries(DB)) {
    const h = crops[crop];
    const g = avgGrowth(h);
    const latest = h[h.length - 1];
    predictions[mandi] = Array.from({ length: 30 }, (_, i) => ({
      date: dateStr(i + 1),
      predicted_price: +(latest + g * (i + 1)).toFixed(2),
    }));
  }

  // selling advice
  let bestPrice = 0, bestDay = '', bestMandi = '';
  for (const [mandi, days] of Object.entries(predictions)) {
    const top = days.reduce((a, b) => a.predicted_price > b.predicted_price ? a : b);
    if (top.predicted_price > bestPrice) {
      bestPrice = top.predicted_price; bestDay = top.date; bestMandi = mandi;
    }
  }

  // comparison
  const comparison = Object.entries(DB)
    .map(([mandi, crops]) => ({ mandi, current_price: crops[crop][crops[crop].length - 1] }))
    .sort((a, b) => b.current_price - a.current_price);

  return { crop, currentPrices, predictions, sellingAdvice: { bestMandi, bestDay, bestPrice }, comparison };
}

/* ── 2. Three.js Background ───────────────────────────────── */
(function initThree() {
  const canvas = document.getElementById('bg-canvas');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 0, 50);

  // ── Particle field (floating seeds / pollen) ──
  const COUNT = 1800;
  const positions = new Float32Array(COUNT * 3);
  const colors    = new Float32Array(COUNT * 3);

  const palette = [
    new THREE.Color('#4caf50'),
    new THREE.Color('#f9a825'),
    new THREE.Color('#2e7d32'),
    new THREE.Color('#a5d6a7'),
    new THREE.Color('#f57f17'),
  ];

  for (let i = 0; i < COUNT; i++) {
    positions[i * 3]     = (Math.random() - 0.5) * 120;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 80;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 60;
    const c = palette[Math.floor(Math.random() * palette.length)];
    colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('color',    new THREE.BufferAttribute(colors, 3));

  const mat = new THREE.PointsMaterial({
    size: 0.55,
    vertexColors: true,
    transparent: true,
    opacity: 0.55,
    sizeAttenuation: true,
  });

  const particles = new THREE.Points(geo, mat);
  scene.add(particles);

  // ── Slow drifting stalks (lines) ──
  const stalkGroup = new THREE.Group();
  for (let i = 0; i < 40; i++) {
    const lGeo = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, 0, 0),
      new THREE.Vector3((Math.random() - 0.5) * 2, 4 + Math.random() * 4, 0),
    ]);
    const lMat = new THREE.LineBasicMaterial({
      color: Math.random() > 0.5 ? 0x4caf50 : 0xf9a825,
      transparent: true, opacity: 0.18,
    });
    const line = new THREE.Line(lGeo, lMat);
    line.position.set(
      (Math.random() - 0.5) * 120,
      (Math.random() - 0.5) * 70,
      (Math.random() - 0.5) * 30,
    );
    stalkGroup.add(line);
  }
  scene.add(stalkGroup);

  // ── Animation ──
  let t = 0;
  function animate() {
    requestAnimationFrame(animate);
    t += 0.0008;

    particles.rotation.y = t * 0.4;
    particles.rotation.x = Math.sin(t * 0.3) * 0.08;

    stalkGroup.rotation.y = t * 0.15;
    stalkGroup.children.forEach((l, i) => {
      l.position.y += Math.sin(t * 2 + i) * 0.003;
    });

    renderer.render(scene, camera);
  }
  animate();

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });
})();

/* ── 3. Live Clock ────────────────────────────────────────── */
const clockEl = document.getElementById('live-time');
function updateClock() {
  clockEl.textContent = new Date().toLocaleString('en-IN', {
    dateStyle: 'medium', timeStyle: 'medium',
  });
}
updateClock();
setInterval(updateClock, 1000);

/* ── 4. Chart instance ────────────────────────────────────── */
let chartInstance = null;

const MANDI_COLORS = {
  Chennai:  { border: '#4caf50', bg: 'rgba(76,175,80,0.12)' },
  Tanjavur: { border: '#f9a825', bg: 'rgba(249,168,37,0.12)' },
  Trichy:   { border: '#29b6f6', bg: 'rgba(41,182,246,0.12)' },
};

function renderChart(predictions) {
  const labels = predictions[Object.keys(predictions)[0]].map(d => d.date);
  const datasets = Object.entries(predictions).map(([mandi, days]) => ({
    label: mandi,
    data: days.map(d => d.predicted_price),
    borderColor: MANDI_COLORS[mandi]?.border ?? '#fff',
    backgroundColor: MANDI_COLORS[mandi]?.bg ?? 'transparent',
    borderWidth: 2,
    pointRadius: 0,
    tension: 0.4,
    fill: true,
  }));

  const ctx = document.getElementById('prediction-chart').getContext('2d');
  if (chartInstance) chartInstance.destroy();

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: {
          labels: { color: '#a5d6a7', font: { size: 12 } },
        },
        tooltip: {
          backgroundColor: '#1a2e1d',
          borderColor: 'rgba(76,175,80,0.3)',
          borderWidth: 1,
          titleColor: '#f9a825',
          bodyColor: '#e8f5e9',
          callbacks: {
            label: ctx => ` ${ctx.dataset.label}: ₹${ctx.parsed.y.toLocaleString('en-IN')}`,
          },
        },
      },
      scales: {
        x: {
          ticks: { color: '#a5d6a7', maxTicksLimit: 8, font: { size: 11 } },
          grid: { color: 'rgba(76,175,80,0.07)' },
        },
        y: {
          ticks: {
            color: '#a5d6a7',
            font: { size: 11 },
            callback: v => '₹' + v.toLocaleString('en-IN'),
          },
          grid: { color: 'rgba(76,175,80,0.07)' },
        },
      },
    },
  });
}

/* ── 5. UI Renderers ──────────────────────────────────────── */
function renderPriceCards(currentPrices) {
  const grid = document.getElementById('price-grid');
  grid.innerHTML = '';
  for (const [mandi, data] of Object.entries(currentPrices)) {
    const t = data.trend_percent;
    const tClass = t > 0 ? 'up' : t < 0 ? 'down' : 'flat';
    const tIcon  = t > 0 ? '▲' : t < 0 ? '▼' : '●';
    grid.innerHTML += `
      <div class="price-card">
        <div class="card-mandi">${mandi}</div>
        <div class="card-price">₹${data.price.toLocaleString('en-IN')}<span class="card-unit">/ qtl</span></div>
        <span class="card-trend ${tClass}">${tIcon} ${Math.abs(t)}%</span>
      </div>`;
  }
}

function renderRanking(comparison) {
  const list = document.getElementById('ranking-list');
  list.innerHTML = '';
  const max = comparison[0].current_price;
  const badges = ['gold', 'silver', 'bronze'];
  comparison.forEach((item, i) => {
    const pct = ((item.current_price / max) * 100).toFixed(1);
    list.innerHTML += `
      <div class="rank-row">
        <div class="rank-badge ${badges[i] ?? 'other'}">${i + 1}</div>
        <div class="rank-mandi">${item.mandi}</div>
        <div class="rank-bar-wrap"><div class="rank-bar" style="width:${pct}%"></div></div>
        <div class="rank-price">₹${item.current_price.toLocaleString('en-IN')}</div>
      </div>`;
  });
}

function renderAdvice(advice) {
  document.getElementById('advice-text').textContent =
    `Sell at ${advice.bestMandi} around ${advice.bestDay} for the highest predicted price of ₹${advice.bestPrice.toLocaleString('en-IN')} / qtl`;
}

/* ── 6. Main Update ───────────────────────────────────────── */
function update(crop) {
  const data = analyze(crop);
  renderPriceCards(data.currentPrices);
  renderRanking(data.comparison);
  renderAdvice(data.sellingAdvice);
  renderChart(data.predictions);
}

/* ── 7. Crop Pill Interaction ─────────────────────────────── */
let activeCrop = 'rice';
document.getElementById('crop-pills').addEventListener('click', e => {
  const pill = e.target.closest('.pill');
  if (!pill) return;
  document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
  pill.classList.add('active');
  activeCrop = pill.dataset.crop;
  update(activeCrop);
});

/* ── 8. Boot ──────────────────────────────────────────────── */
update(activeCrop);
