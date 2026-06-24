/* =========================================================
   AgroAI — yield.js
   Yield prediction page logic
   ========================================================= */

'use strict';

let yieldCompChartInstance = null;
let featureChartInstance   = null;

document.addEventListener('DOMContentLoaded', () => {
  requireAuth();
  populateSidebarUser();
  prefillFromUser();

  const form = document.getElementById('yieldForm');
  if (form) form.addEventListener('submit', handleYieldSubmit);
});

// Pre-fill region from user profile
function prefillFromUser() {
  const user = getUser();
  if (!user?.region) return;
  const regionSel = document.getElementById('yRegion');
  if (regionSel) {
    for (let opt of regionSel.options) {
      if (opt.value === user.region || opt.text === user.region) {
        opt.selected = true;
        break;
      }
    }
  }
}

// ── Form Submit ──────────────────────────────────────────
async function handleYieldSubmit(e) {
  e.preventDefault();
  const btn = document.getElementById('yieldSubmitBtn');

  const params = {
    crop_type:       document.getElementById('yCrop').value,
    region:          document.getElementById('yRegion').value,
    farm_size:       parseFloat(document.getElementById('yFarmSize').value),
    rainfall_mm:     parseFloat(document.getElementById('yRainfall').value),
    avg_temp:        parseFloat(document.getElementById('yTemp').value),
    soil_ph:         parseFloat(document.getElementById('ySoilPH').value),
    soil_moisture:   parseFloat(document.getElementById('ySoilMoisture').value),
    fertilizer_kg_ha:parseFloat(document.getElementById('yFertilizer').value),
    season:          document.getElementById('ySeason').value,
  };

  // Basic validation
  const required = ['crop_type','region','farm_size','rainfall_mm','avg_temp','soil_ph','soil_moisture','fertilizer_kg_ha'];
  for (const key of required) {
    if (!params[key] && params[key] !== 0) {
      alert(`Please fill in all required fields.`);
      return;
    }
  }

  setButtonLoading(btn, true);
  try {
    const result = await fetchYieldPrediction(params);
    displayYieldResult(result, params);
  } catch (err) {
    alert('Yield prediction failed. Please try again.');
  } finally {
    setButtonLoading(btn, false);
  }
}

// ── Display Result ───────────────────────────────────────
function displayYieldResult(r, params) {
  const section = document.getElementById('yieldResult');
  if (!section) return;

  // Summary stats
  setText('yieldKgHa',      r.predicted_kg_ha?.toLocaleString() + ' kg/ha');
  setText('yieldTotal',     r.predicted_total?.toLocaleString() + ' kg');
  setText('yieldTotalNote', `For ${params.farm_size} ha farm`);
  setText('yieldConfidence',`${r.confidence}%`);
  setText('yieldMAPE',      `±${r.mape}% MAPE · R² = ${r.model_r2}`);

  const ratingEl = document.getElementById('yieldRating');
  if (ratingEl) {
    const col = r.rating === 'ABOVE AVERAGE' ? 'var(--clr-green-600)'
              : r.rating === 'AVERAGE'        ? '#b7950b'
              : '#c0392b';
    ratingEl.innerHTML = `<span style="color:${col};font-weight:600">
      <i class="fa-solid fa-${r.rating === 'ABOVE AVERAGE' ? 'arrow-trend-up' : r.rating === 'AVERAGE' ? 'minus' : 'arrow-trend-down'}"></i>
      ${r.rating}</span>`;
  }

  section.style.display = 'block';
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });

  renderYieldCompChart(r);
  renderFeatureImportanceChart(r);
  renderYieldAdvice(r.advice);
}

// ── Comparison Chart ─────────────────────────────────────
function renderYieldCompChart(r) {
  const ctx = document.getElementById('yieldCompChart');
  if (!ctx) return;
  if (yieldCompChartInstance) yieldCompChartInstance.destroy();

  const labels  = ['Regional Min', 'Historical Avg', 'Your Prediction', 'Regional Max'];
  const values  = [
    Math.round(r.historical_avg * 0.55),
    r.historical_avg,
    r.predicted_kg_ha,
    Math.round(r.historical_avg * 1.40),
  ];
  const colours = ['#e8d5b7','#b08256','#3a9142','#245929'];

  yieldCompChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: colours,
        borderColor: colours,
        borderWidth: 1,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: c => `${c.raw.toLocaleString()} kg/ha` } },
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 10 } } },
        y: {
          grid: { color: 'rgba(0,0,0,.04)' },
          ticks: { font: { size: 10 }, callback: v => `${v.toLocaleString()}` },
        },
      },
      // Error bar for prediction
      annotation: {},
    },
  });
}

// ── Feature Importance Chart ─────────────────────────────
function renderFeatureImportanceChart(r) {
  const ctx = document.getElementById('featureChart');
  if (!ctx) return;
  if (featureChartInstance) featureChartInstance.destroy();

  const features  = Object.keys(r.feature_importance);
  const values    = Object.values(r.feature_importance).map(v => +(v * 100).toFixed(1));
  const colours   = ['#1e6b8a','#3a9142','#b08256','#8b6340','#52b05b','#74c47c'];

  featureChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: features,
      datasets: [{
        data: values,
        backgroundColor: colours,
        borderColor: '#ffffff',
        borderWidth: 2,
        hoverOffset: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { font: { size: 10 }, boxWidth: 12, padding: 10 },
        },
        tooltip: { callbacks: { label: c => `${c.label}: ${c.raw}%` } },
      },
      cutout: '60%',
    },
  });
}

// ── Advice Panel ─────────────────────────────────────────
function renderYieldAdvice(tips) {
  const container = document.getElementById('yieldAdvice');
  if (!container || !tips?.length) return;

  container.innerHTML = tips.map(tip => `
    <div style="display:flex;align-items:flex-start;gap:14px;padding:14px 0;border-bottom:1px solid var(--clr-border)">
      <i class="${tip.icon}" style="color:${tip.color};font-size:1.1rem;margin-top:2px;flex-shrink:0"></i>
      <p style="font-size:0.9rem;color:var(--clr-text-muted);line-height:1.6;margin:0">${tip.text}</p>
    </div>`).join('');
}

// ── Helper ───────────────────────────────────────────────
function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}
