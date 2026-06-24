/* =========================================================
   AgroAI — weather.js
   Weather page: current conditions, forecast, charts
   ========================================================= */

'use strict';

let rainfallChart = null;
let tempChart     = null;

document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  populateSidebarUser();

  // Pre-select user's region in dropdown
  const user = getUser();
  const sel  = document.getElementById('locationSelect');
  if (sel && user?.region) {
    for (let opt of sel.options) {
      if (opt.value.toLowerCase() === user.region.toLowerCase()) {
        opt.selected = true;
        break;
      }
    }
  }

  await loadWeatherForLocation(sel?.value || 'Lusaka');
});

window.loadWeatherForLocation = async (location) => {
  const [current, forecast] = await Promise.all([
    fetchWeather(location),
    fetchForecast(location),
  ]);
  renderCurrentWeather(current);
  renderForecastCards(forecast);
  renderForecastCharts(forecast);
  renderAdvisory(current);
  renderThresholds(current);
};

window.refreshAllWeather = async () => {
  const icon = document.getElementById('refreshIcon');
  if (icon) icon.classList.add('fa-spin');
  const loc = document.getElementById('locationSelect')?.value || 'Lusaka';
  await loadWeatherForLocation(loc);
  if (icon) icon.classList.remove('fa-spin');
};

// ── Current Weather ──────────────────────────────────────
function renderCurrentWeather(w) {
  const iconMap = {
    'sun':        'fa-sun',
    'cloud-sun':  'fa-cloud-sun',
    'cloud':      'fa-cloud',
    'cloud-rain': 'fa-cloud-rain',
    'cloud-bolt': 'fa-cloud-bolt',
  };
  setText('wLoc', `${w.location}, Zambia`);
  setText('wTmp', `${w.temperature}°C`);
  setText('wDsc', w.description);
  setText('wHum', `${w.humidity}%`);
  setText('wWnd', `${w.wind_speed}`);
  setText('wRai', `${w.rainfall_today}mm`);
  const ico = document.getElementById('wIco');
  if (ico) ico.innerHTML = `<i class="fa-solid ${iconMap[w.icon] || 'fa-cloud-sun'}"></i>`;
}

// ── Forecast Cards ───────────────────────────────────────
function renderForecastCards(forecast) {
  const container = document.getElementById('forecastCards');
  if (!container || !forecast?.daily) return;
  const iconMap = {
    'sun':'fa-sun','cloud-sun':'fa-cloud-sun','cloud':'fa-cloud',
    'cloud-rain':'fa-cloud-rain','cloud-bolt':'fa-cloud-bolt'
  };
  container.innerHTML = forecast.daily.map((d, i) => `
    <div style="
      text-align:center;
      background:${i === 0 ? 'var(--clr-green-900)' : 'var(--clr-surface)'};
      color:${i === 0 ? 'var(--clr-white)' : 'var(--clr-text)'};
      border:1.5px solid ${i === 0 ? 'var(--clr-green-700)' : 'var(--clr-border)'};
      border-radius:var(--radius-md);
      padding:16px 8px;
    ">
      <div style="font-size:0.78rem;font-weight:600;letter-spacing:.05em;text-transform:uppercase;
        color:${i === 0 ? 'var(--clr-green-300)' : 'var(--clr-text-muted)'};margin-bottom:10px">
        ${i === 0 ? 'Today' : d.day}
      </div>
      <div style="font-size:1.6rem;color:${i === 0 ? 'var(--clr-green-400)' : 'var(--clr-earth-400)'};margin-bottom:10px">
        <i class="fa-solid ${iconMap[d.icon] || 'fa-cloud-sun'}"></i>
      </div>
      <div style="font-size:0.95rem;font-weight:700;margin-bottom:4px">${d.high}°</div>
      <div style="font-size:0.8rem;color:${i === 0 ? 'rgba(255,255,255,.6)' : 'var(--clr-text-muted)'}">
        ${d.low}° low
      </div>
      <div style="margin-top:10px;font-size:0.78rem;display:flex;align-items:center;justify-content:center;gap:4px;
        color:${d.rainfall > 5 ? (i===0?'var(--clr-green-300)':'var(--clr-sky-400)') : (i===0?'rgba(255,255,255,.5)':'var(--clr-text-muted)')}">
        <i class="fa-solid fa-droplet" style="font-size:.65rem"></i>
        ${d.rainfall}mm
      </div>
    </div>`).join('');
}

// ── Forecast Charts ──────────────────────────────────────
function renderForecastCharts(forecast) {
  if (!forecast?.daily) return;
  const labels  = forecast.daily.map(d => d.day);
  const rains   = forecast.daily.map(d => d.rainfall);
  const highs   = forecast.daily.map(d => d.high);
  const lows    = forecast.daily.map(d => d.low);

  // Rainfall
  const rCtx = document.getElementById('rainfallForecastChart');
  if (rCtx) {
    if (rainfallChart) rainfallChart.destroy();
    rainfallChart = new Chart(rCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Rainfall (mm)',
          data: rains,
          backgroundColor: 'rgba(30,107,138,.65)',
          borderColor: 'rgba(30,107,138,.9)',
          borderWidth: 1,
          borderRadius: 4,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        aspectRatio: 2.2,
        plugins: { legend:{display:false} },
        scales: {
          x: { grid:{display:false}, ticks:{font:{size:11}} },
          y: { grid:{color:'rgba(0,0,0,.04)'}, ticks:{font:{size:11},callback:v=>`${v}mm`} },
        },
      },
    });
  }

  // Temperature
  const tCtx = document.getElementById('tempForecastChart');
  if (tCtx) {
    if (tempChart) tempChart.destroy();
    tempChart = new Chart(tCtx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'High (°C)',
            data: highs,
            borderColor: '#b08256',
            backgroundColor: 'rgba(176,130,86,.12)',
            fill: true,
            tension: 0.4,
            pointRadius: 4,
            pointBackgroundColor: '#b08256',
          },
          {
            label: 'Low (°C)',
            data: lows,
            borderColor: '#3a9142',
            backgroundColor: 'rgba(58,145,66,.08)',
            fill: true,
            tension: 0.4,
            pointRadius: 4,
            pointBackgroundColor: '#3a9142',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        aspectRatio: 2.2,
        plugins: { legend:{position:'top',labels:{font:{size:11},boxWidth:12}} },
        scales: {
          x: { grid:{display:false}, ticks:{font:{size:11}} },
          y: { grid:{color:'rgba(0,0,0,.04)'}, ticks:{font:{size:11},callback:v=>`${v}°C`} },
        },
      },
    });
  }
}

// ── Advisory Panel ───────────────────────────────────────
function renderAdvisory(w) {
  const container = document.getElementById('weatherAdvisory');
  if (!container) return;

  const advisories = [];

  if (w.rainfall_today > 15) {
    advisories.push({ icon:'fa-cloud-rain', color:'var(--clr-sky-600)', title:'Heavy Rainfall Alert',
      text:'Significant rainfall expected. Avoid field operations. Check drainage on plots to prevent waterlogging.' });
  } else if (w.rainfall_today > 5) {
    advisories.push({ icon:'fa-droplet', color:'var(--clr-sky-600)', title:'Moderate Rainfall',
      text:'Good soil moisture conditions. Monitor saturation levels before undertaking tillage operations.' });
  }

  if (w.temperature > 34) {
    advisories.push({ icon:'fa-temperature-high', color:'#e74c3c', title:'High Temperature Advisory',
      text:`Current temperature of ${w.temperature}°C may stress crops. Ensure adequate soil moisture and consider morning field operations.` });
  } else if (w.temperature >= 22 && w.temperature <= 28) {
    advisories.push({ icon:'fa-sun', color:'var(--clr-green-600)', title:'Optimal Temperature Range',
      text:`Temperature of ${w.temperature}°C is within the optimal range for most Zambian crops. Good day for planting or field inspections.` });
  }

  if (w.humidity > 80) {
    advisories.push({ icon:'fa-triangle-exclamation', color:'#f39c12', title:'High Humidity — Disease Risk',
      text:'High humidity increases the risk of fungal diseases (grey leaf spot, northern leaf blight). Inspect crops and consider preventive fungicide.' });
  }

  if (w.wind_speed > 40) {
    advisories.push({ icon:'fa-wind', color:'#e74c3c', title:'Strong Wind Warning',
      text:'Wind speeds may cause lodging in tall crops. Postpone pesticide application — spray drift risk is high.' });
  }

  if (!advisories.length) {
    advisories.push({ icon:'fa-circle-check', color:'var(--clr-green-600)', title:'Favourable Conditions',
      text:'Current weather conditions are generally favourable for agricultural operations in your region. Good day for fieldwork.' });
  }

  container.innerHTML = advisories.map(a => `
    <div style="display:flex;gap:14px;align-items:flex-start;padding:12px 0;border-bottom:1px solid var(--clr-border)">
      <i class="fa-solid ${a.icon}" style="color:${a.color};font-size:1.1rem;margin-top:2px;flex-shrink:0"></i>
      <div>
        <strong style="font-size:0.88rem;color:var(--clr-earth-800);display:block;margin-bottom:2px">${a.title}</strong>
        <span style="font-size:0.83rem;color:var(--clr-text-muted);line-height:1.6">${a.text}</span>
      </div>
    </div>`).join('');
}

// ── Thresholds Grid ──────────────────────────────────────
function renderThresholds(w) {
  const thresholds = [
    { label:'Optimal Temp',     ideal:'22–28°C',     current:`${w.temperature}°C`,
      ok: w.temperature >= 22 && w.temperature <= 28 },
    { label:'Min Rainfall',     ideal:'≥ 600mm/season', current:`${w.rainfall_today}mm today`,
      ok: true },
    { label:'Humidity',         ideal:'50–75%',       current:`${w.humidity}%`,
      ok: w.humidity >= 50 && w.humidity <= 75 },
    { label:'Wind Speed',       ideal:'< 30 km/h',    current:`${w.wind_speed} km/h`,
      ok: w.wind_speed < 30 },
  ];

  const container = document.getElementById('thresholdGrid');
  if (!container) return;
  container.innerHTML = thresholds.map(t => `
    <div style="padding:16px;border:1.5px solid ${t.ok?'var(--clr-green-300)':'var(--clr-border)'};
      border-radius:var(--radius-md);background:${t.ok?'var(--clr-green-50)':'var(--clr-white)'}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
        <span style="font-size:0.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--clr-text-muted)">${t.label}</span>
        <i class="fa-solid fa-${t.ok?'circle-check':'circle-xmark'}"
          style="color:${t.ok?'var(--clr-green-500)':'#e74c3c'}"></i>
      </div>
      <div style="font-size:1rem;font-weight:700;color:var(--clr-earth-800);margin-bottom:4px">${t.current}</div>
      <div style="font-size:0.75rem;color:var(--clr-text-muted)">Ideal: ${t.ideal}</div>
    </div>`).join('');
}

function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}
