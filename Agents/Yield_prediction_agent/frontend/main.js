/* main.js — Yield Prediction Agent Frontend */

// ── Live Clock ──
const clockEl = document.getElementById('live-time');
function updateClock() {
  clockEl.textContent = new Date().toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'medium' });
}
updateClock();
setInterval(updateClock, 1000);

// ── Three.js Background ──
(function initBg() {
  const canvas = document.getElementById('bg-canvas');
  if (!canvas || typeof THREE === 'undefined') return;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 0, 50);

  const COUNT = 1200;
  const pos = new Float32Array(COUNT * 3);
  const col = new Float32Array(COUNT * 3);
  const palette = [new THREE.Color('#4caf50'), new THREE.Color('#f9a825'), new THREE.Color('#2e7d32'), new THREE.Color('#a5d6a7')];
  for (let i = 0; i < COUNT; i++) {
    pos[i*3]   = (Math.random()-0.5)*120;
    pos[i*3+1] = (Math.random()-0.5)*80;
    pos[i*3+2] = (Math.random()-0.5)*60;
    const c = palette[Math.floor(Math.random()*palette.length)];
    col[i*3]=c.r; col[i*3+1]=c.g; col[i*3+2]=c.b;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.5, vertexColors: true, transparent: true, opacity: 0.45 }));
  scene.add(pts);

  let t = 0;
  (function animate() {
    requestAnimationFrame(animate);
    t += 0.0006;
    pts.rotation.y = t * 0.3;
    pts.rotation.x = Math.sin(t * 0.2) * 0.06;
    renderer.render(scene, camera);
  })();

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });
})();

// ── Chart ──
let ndviChart = null;

function renderChart(ndviSeries) {
  const labels = ndviSeries.map((_, i) => `T${i + 1}`);
  const ctx = document.getElementById('ndvi-chart').getContext('2d');
  if (ndviChart) ndviChart.destroy();
  ndviChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'NDVI',
        data: ndviSeries,
        borderColor: '#4caf50',
        backgroundColor: 'rgba(76,175,80,0.15)',
        borderWidth: 2,
        pointRadius: 5,
        pointBackgroundColor: '#f9a825',
        tension: 0.4,
        fill: true,
      }],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { labels: { color: '#a5d6a7' } },
        tooltip: {
          backgroundColor: '#1a2e1d',
          titleColor: '#f9a825',
          bodyColor: '#e8f5e9',
        },
      },
      scales: {
        x: { ticks: { color: '#a5d6a7' }, grid: { color: 'rgba(76,175,80,0.07)' } },
        y: { min: 0, max: 1, ticks: { color: '#a5d6a7' }, grid: { color: 'rgba(76,175,80,0.07)' } },
      },
    },
  });
}

// ── Render Results ──
function renderResults(data) {
  document.getElementById('results').style.display = 'block';

  const stats = [
    { label: 'Predicted Yield', value: data.prediction.yield, unit: 'tons/ha' },
    { label: 'Biomass', value: data.prediction.biomass, unit: 'tons/ha' },
    { label: 'Adjusted Biomass', value: data.prediction.adjusted_biomass, unit: 'tons/ha' },
    { label: 'Current NDVI', value: data.current_ndvi, unit: '' },
  ];

  document.getElementById('stats-grid').innerHTML = stats.map(s => `
    <div class="stat-card">
      <div class="stat-label">${s.label}</div>
      <div class="stat-value">${s.value}</div>
      ${s.unit ? `<div class="stat-unit">${s.unit}</div>` : ''}
    </div>
  `).join('');

  document.getElementById('harvest-status').textContent = data.harvest.status;
  document.getElementById('harvest-days').textContent =
    data.harvest.days_to_harvest === 0
      ? 'Ready to harvest now!'
      : `~${data.harvest.days_to_harvest} days to harvest`;

  document.getElementById('carbon-value').textContent = data.carbon_sequestration.estimated_carbon;
  document.getElementById('growth-stage').textContent = data.growth_stage;
  document.getElementById('ndvi-trend').textContent = `Trend: ${data.ndvi_trend}`;

  const ndviSeries = document.getElementById('ndvi-series').value
    .split(',').map(v => parseFloat(v.trim())).filter(v => !isNaN(v));
  renderChart(ndviSeries);
}

// ── API Call ──
async function runAnalysis() {
  const btn = document.getElementById('analyze-btn');
  btn.textContent = '⏳ Analyzing…';
  btn.disabled = true;

  const ndviRaw = document.getElementById('ndvi-series').value
    .split(',').map(v => parseFloat(v.trim())).filter(v => !isNaN(v));

  const payload = {
    crop_type: document.getElementById('crop-type').value,
    days_after_planting: parseInt(document.getElementById('days-planted').value),
    soil_factor: parseFloat(document.getElementById('soil-factor').value),
    weather_factor: parseFloat(document.getElementById('weather-factor').value),
    ndvi_series: ndviRaw,
  };

  try {
    const res = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (data.error) {
      alert('Error: ' + data.error);
    } else {
      renderResults(data);
    }
  } catch (e) {
    alert('Connection failed. Make sure the Flask server is running.');
  } finally {
    btn.textContent = '🔍 Analyze Yield';
    btn.disabled = false;
  }
}
