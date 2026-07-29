const CITY_DATA = {
  Chennai: {
    generated_at: new Date().toISOString(),
    current_weather: {
      temperature: 31.4,
      humidity: 68,
      pressure: 1008,
      wind_speed: 3.8,
      description: 'Partly cloudy',
    },
    forecast: [
      { datetime: 'Day 1', temperature: 31, humidity: 67, rain: 0, wind_speed: 4 },
      { datetime: 'Day 2', temperature: 32, humidity: 66, rain: 4, wind_speed: 5 },
      { datetime: 'Day 3', temperature: 30, humidity: 70, rain: 12, wind_speed: 3 },
      { datetime: 'Day 4', temperature: 29, humidity: 73, rain: 18, wind_speed: 4 },
      { datetime: 'Day 5', temperature: 31, humidity: 65, rain: 0, wind_speed: 4 },
      { datetime: 'Day 6', temperature: 33, humidity: 60, rain: 0, wind_speed: 6 },
      { datetime: 'Day 7', temperature: 34, humidity: 59, rain: 0, wind_speed: 5 },
    ],
    irrigation_advice: {
      crop_stage: 'Flowering',
      estimated_evapotranspiration_mm_day: 16.65,
      expected_rain_mm: 34,
      recommendation: 'Moderate irrigation recommended.',
      soil_moisture: 38.5,
    },
    alerts: ['No extreme weather detected.'],
  },
  Tanjavur: {
    generated_at: new Date().toISOString(),
    current_weather: {
      temperature: 30.9,
      humidity: 72,
      pressure: 1006,
      wind_speed: 3.4,
      description: 'Light shower',
    },
    forecast: [
      { datetime: 'Day 1', temperature: 30, humidity: 70, rain: 8, wind_speed: 4 },
      { datetime: 'Day 2', temperature: 29, humidity: 72, rain: 12, wind_speed: 3 },
      { datetime: 'Day 3', temperature: 28, humidity: 75, rain: 20, wind_speed: 4 },
      { datetime: 'Day 4', temperature: 29, humidity: 71, rain: 6, wind_speed: 4 },
      { datetime: 'Day 5', temperature: 30, humidity: 69, rain: 2, wind_speed: 5 },
      { datetime: 'Day 6', temperature: 31, humidity: 68, rain: 0, wind_speed: 6 },
      { datetime: 'Day 7', temperature: 31, humidity: 67, rain: 0, wind_speed: 5 },
    ],
    irrigation_advice: {
      crop_stage: 'Vegetative',
      estimated_evapotranspiration_mm_day: 14.98,
      expected_rain_mm: 48,
      recommendation: 'Irrigate lightly after the next dry day.',
      soil_moisture: 45.0,
    },
    alerts: ['Precipitation expected, delay watering until midday.'],
  },
  Trichy: {
    generated_at: new Date().toISOString(),
    current_weather: {
      temperature: 32.3,
      humidity: 64,
      pressure: 1009,
      wind_speed: 4.1,
      description: 'Hazy sun',
    },
    forecast: [
      { datetime: 'Day 1', temperature: 32, humidity: 64, rain: 0, wind_speed: 5 },
      { datetime: 'Day 2', temperature: 34, humidity: 60, rain: 0, wind_speed: 6 },
      { datetime: 'Day 3', temperature: 33, humidity: 61, rain: 0, wind_speed: 4 },
      { datetime: 'Day 4', temperature: 31, humidity: 65, rain: 2, wind_speed: 5 },
      { datetime: 'Day 5', temperature: 30, humidity: 68, rain: 6, wind_speed: 4 },
      { datetime: 'Day 6', temperature: 31, humidity: 66, rain: 0, wind_speed: 5 },
      { datetime: 'Day 7', temperature: 32, humidity: 64, rain: 0, wind_speed: 4 },
    ],
    irrigation_advice: {
      crop_stage: 'Flowering',
      estimated_evapotranspiration_mm_day: 15.4,
      expected_rain_mm: 8,
      recommendation: 'Prioritize early morning irrigation.',
      soil_moisture: 41.2,
    },
    alerts: ['No extreme weather detected.'],
  },
};

let currentCity = 'Chennai';
let tempChart = null;

function setActiveCity(city) {
  currentCity = city;
  document.querySelectorAll('.city-pills .pill').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.city === city);
  });
  renderCityData(CITY_DATA[city]);
}

function buildForecastCard(day) {
  const rainIcon = day.rain > 0 ? '🌧' : '☀️';
  return `
    <div class="forecast-card">
      <div class="forecast-day">${day.datetime}</div>
      <div class="forecast-icon">${rainIcon}</div>
      <div class="forecast-temp">${day.temperature}°C</div>
      <div class="forecast-detail">💧 ${day.rain} mm</div>
      <div class="forecast-detail">💨 ${day.wind_speed} m/s</div>
    </div>
  `;
}

function renderCityData(data) {
  const cw = data.current_weather;
  const ir = data.irrigation_advice;

  document.getElementById('live-time').textContent = new Date(data.generated_at).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
  document.getElementById('big-temp').textContent = `${cw.temperature}°C`;
  document.getElementById('cw-desc').textContent = cw.description;
  document.getElementById('cw-humidity').textContent = `${cw.humidity}%`;
  document.getElementById('cw-pressure').textContent = `${cw.pressure} hPa`;
  document.getElementById('cw-wind').textContent = `${cw.wind_speed} m/s`;

  document.getElementById('ir-stage').textContent = ir.crop_stage;
  document.getElementById('ir-et').textContent = `${ir.estimated_evapotranspiration_mm_day} mm/day`;
  document.getElementById('ir-rain').textContent = `${ir.expected_rain_mm} mm`;
  document.getElementById('ir-rec').textContent = ir.recommendation;
  document.getElementById('moisture-fill').style.width = `${ir.soil_moisture}%`;
  document.getElementById('moisture-val').textContent = `${ir.soil_moisture}%`;

  const forecastGrid = document.getElementById('forecast-grid');
  forecastGrid.innerHTML = data.forecast.map(buildForecastCard).join('');

  const alertsGrid = document.getElementById('alerts-grid');
  alertsGrid.innerHTML = data.alerts
    .map(alert => {
      const safe = alert.toLowerCase().includes('no extreme');
      return `<div class="alert-card ${safe ? 'safe' : ''}">${safe ? '✅' : '⚠️'} ${alert}</div>`;
    })
    .join('');

  updateChart(data.forecast);
}

function updateChart(forecast) {
  const labels = forecast.map(day => day.datetime);
  const temperatures = forecast.map(day => day.temperature);
  const humidity = forecast.map(day => day.humidity);

  const ctx = document.getElementById('temp-chart').getContext('2d');
  if (tempChart) {
    tempChart.data.labels = labels;
    tempChart.data.datasets[0].data = temperatures;
    tempChart.data.datasets[1].data = humidity;
    tempChart.update();
    return;
  }

  tempChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Temperature',
          data: temperatures,
          borderColor: '#4caf50',
          backgroundColor: 'rgba(76,175,80,0.18)',
          borderWidth: 2,
          tension: 0.4,
          fill: true,
          pointRadius: 3,
        },
        {
          label: 'Humidity',
          data: humidity,
          borderColor: '#81d4fa',
          backgroundColor: 'rgba(129,212,250,0.16)',
          borderWidth: 2,
          tension: 0.4,
          fill: true,
          pointRadius: 3,
        },
      ],
    },
    options: {
      responsive: true,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { labels: { color: '#c8f5d2' } },
      },
      scales: {
        x: { ticks: { color: '#c8f5d2' }, grid: { color: 'rgba(255,255,255,0.08)' } },
        y: { ticks: { color: '#c8f5d2' }, grid: { color: 'rgba(255,255,255,0.08)' } },
      },
    },
  });
}

function initScene() {
  const canvas = document.getElementById('bg-canvas');
  if (!canvas) return;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x07140b, 8, 62);

  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 8, 24);

  scene.add(new THREE.AmbientLight(0x5c7b6a, 1.0));
  const sun = new THREE.DirectionalLight(0xb9f5ff, 1.1);
  sun.position.set(14, 20, 12);
  scene.add(sun);

  const sky = new THREE.Mesh(
    new THREE.SphereGeometry(90, 24, 24),
    new THREE.MeshBasicMaterial({ color: 0x0b211b, side: THREE.BackSide })
  );
  scene.add(sky);

  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(100, 80, 80, 80),
    new THREE.MeshStandardMaterial({ color: 0x122b1e, roughness: 0.95 })
  );
  ground.rotation.x = -Math.PI / 2;
  scene.add(ground);

  const orbs = [];
  const orbColors = [0x4caf50, 0x81d4fa, 0xffcf44];
  for (let i = 0; i < 3; i++) {
    const orb = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.1, 2),
      new THREE.MeshStandardMaterial({ color: orbColors[i], emissive: orbColors[i], emissiveIntensity: 0.35, transparent: true, opacity: 0.7 })
    );
    orb.position.set(-8 + i * 8, 7 + i * 0.8, -6 + i * 3);
    orb.userData.phase = Math.random() * Math.PI * 2;
    orbs.push(orb);
    scene.add(orb);
  }

  const cloudMaterial = new THREE.MeshPhongMaterial({ color: 0xdfe7f2, transparent: true, opacity: 0.35 });
  for (let i = 0; i < 4; i++) {
    const cloud = new THREE.Mesh(new THREE.SphereGeometry(2.4, 12, 12), cloudMaterial);
    cloud.position.set(-22 + i * 14, 10 + (i % 2) * 1.2, -8 + i * 2);
    cloud.scale.set(1.6, 0.75, 1.1);
    scene.add(cloud);
  }

  const field = new THREE.Group();
  for (let x = -14; x <= 14; x += 4) {
    for (let z = -10; z <= 10; z += 4) {
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.08, 0.9, 6), new THREE.MeshStandardMaterial({ color: 0x2e6e3f }));
      stem.position.set(x + Math.sin(z * 0.2) * 0.4, 0.45, z + Math.cos(x * 0.2) * 0.3);
      field.add(stem);
    }
  }
  scene.add(field);

  const particles = new THREE.BufferGeometry();
  const count = 500;
  const points = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    points[i * 3] = (Math.random() - 0.5) * 90;
    points[i * 3 + 1] = Math.random() * 24 + 2;
    points[i * 3 + 2] = (Math.random() - 0.5) * 60;
  }
  particles.setAttribute('position', new THREE.BufferAttribute(points, 3));
  scene.add(new THREE.Points(particles, new THREE.PointsMaterial({ color: 0x8ce9c8, size: 0.08, transparent: true, opacity: 0.45 })));

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();

    camera.position.x = Math.sin(t * 0.03) * 22;
    camera.position.z = Math.cos(t * 0.03) * 22;
    camera.lookAt(0, 5, 0);

    orbs.forEach(orb => {
      orb.position.y = 7 + Math.sin(t * 1.3 + orb.userData.phase) * 0.5;
    });

    scene.children.forEach(obj => {
      if (obj.isMesh && obj.geometry.type === 'SphereGeometry' && obj.material.opacity === 0.35) {
        obj.rotation.y += 0.002;
      }
    });

    renderer.render(scene, camera);
  }
  animate();

  window.addEventListener('resize', () => {
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  });
}

function init() {
  document.getElementById('city-selector').addEventListener('click', event => {
    const button = event.target.closest('.pill');
    if (!button) return;
    setActiveCity(button.dataset.city);
  });

  setActiveCity(currentCity);
  initScene();
}

window.addEventListener('DOMContentLoaded', init);
