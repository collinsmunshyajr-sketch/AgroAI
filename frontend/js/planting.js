/* =========================================================
   AgroAI — planting.js
   Planting time recommendation page logic
   ========================================================= */

'use strict';

let plantingConfChart = null;
let growingCondChart  = null;

document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  populateSidebarUser();
  loadPlantingHistory();

  const form = document.getElementById('plantingForm');
  if (form) form.addEventListener('submit', handlePlantingSubmit);
});

// ── Form Submit ──────────────────────────────────────────
async function handlePlantingSubmit(e) {
  e.preventDefault();
  const btn = document.getElementById('plantingSubmitBtn');

  const params = {
    crop_type:    document.getElementById('cropType').value,
    location:     document.getElementById('plantingLocation').value,
    farm_size:    parseFloat(document.getElementById('farmSize').value) || null,
    soil_type:    document.getElementById('soilType').value || null,
    soil_ph:      parseFloat(document.getElementById('soilPH').value) || null,
    soil_moisture:parseFloat(document.getElementById('soilMoisture').value) || null,
  };

  if (!params.crop_type || !params.location) {
    alert('Please select a crop type and province.');
    return;
  }

  setButtonLoading(btn, true);

  try {
    const result = await fetchPlantingRecommendation(params);
    displayPlantingResult(result);
  } catch (err) {
    alert('Unable to get recommendation. Please try again.');
  } finally {
    setButtonLoading(btn, false);
  }
}

window.getNewRecommendation = () => {
  document.getElementById('plantingForm')?.scrollIntoView({ behavior: 'smooth' });
};

// ── Display Result ───────────────────────────────────────
function displayPlantingResult(r) {
  const resultSection = document.getElementById('plantingResult');
  const card          = document.getElementById('plantingResultCard');
  if (!resultSection || !card) return;

  // Set status colour
  card.className = 'recommendation-card ' +
    (r.status === 'OPTIMAL' ? 'rc-optimal' : r.status === 'CAUTION' ? 'rc-caution' : 'rc-alert');

  // Populate fields
  setText('resultCropName', `${capitalise(r.crop_type)} — ${r.location}`);
  setText('resultWindow',   `Optimal Window: ${r.window_label}`);
  setText('resultStatus',   r.status);
  setText('resultBody',     r.advice);
  setText('resultTemp',     `Temp: ${r.avg_temp}°C avg`);
  setText('resultRainfall', `Rainfall: ${r.expected_rainfall}mm expected`);
  setText('resultSoil',     `Soil: ${r.soil_type || 'Mixed'}, pH ${r.soil_ph || '—'}`);
  setText('resultGDD',      `GDD: ${r.gdd_forecast} (${r.status === 'OPTIMAL' ? 'Optimal' : 'Check'})`);

  const badge = document.getElementById('resultStatus');
  if (badge) {
    badge.className = `badge ${r.status === 'OPTIMAL' ? 'badge-green' : 'badge-warning'}`;
    badge.textContent = r.status;
  }

  resultSection.style.display = 'block';
  resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

  renderPlantingConfidenceChart(r);
  renderGrowingConditionsChart(r);
}

// ── Confidence Chart ─────────────────────────────────────
function renderPlantingConfidenceChart(r) {
  const ctx = document.getElementById('plantingConfChart');
  if (!ctx) return;
  if (plantingConfChart) plantingConfChart.destroy();

  // Build a 14-day window showing confidence score
  const start  = new Date(r.window_start);
  const labels = [];
  const data   = [];
  const base   = r.confidence;

  for (let i = -3; i <= 14; i++) {
    const d = new Date(start.getTime() + i * 86400000);
    labels.push(d.toLocaleDateString('en-ZM', { day:'numeric', month:'short' }));
    // Gaussian-style confidence curve centred on optimal window mid-point
    const peak = (14 - (start - new Date(r.window_end))) / 2;
    const dist = Math.abs(i - peak / 86400000);
    data.push(Math.max(20, Math.round(base - dist * 4)));
  }

  plantingConfChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Confidence (%)',
        data,
        borderColor: '#3a9142',
        backgroundColor: 'rgba(58,145,66,.12)',
        fill: true,
        tension: 0.5,
        pointRadius: 2,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => `${c.raw}% confidence` } } },
      scales: {
        x: { ticks: { font: { size: 10 }, maxRotation: 45 } },
        y: { min: 0, max: 100, ticks: { font: { size: 10 }, callback: v => `${v}%` } },
      },
    },
  });
}

// ── Growing Conditions Chart ─────────────────────────────
function renderGrowingConditionsChart(r) {
  const ctx = document.getElementById('growingCondChart');
  if (!ctx) return;
  if (growingCondChart) growingCondChart.destroy();

  growingCondChart = new Chart(ctx, {
    type: 'radar',
    data: {
      labels: ['Rainfall', 'Temperature', 'Soil Moisture', 'Soil pH', 'Sunlight', 'Wind'],
      datasets: [
        {
          label: 'Current Conditions',
          data: [
            Math.min(100, Math.round((r.expected_rainfall / 80) * 100)),
            Math.min(100, Math.round((r.avg_temp / 28) * 100)),
            r.soil_moisture || 60,
            r.soil_ph ? Math.round((r.soil_ph / 8) * 100) : 75,
            80,
            65,
          ],
          backgroundColor: 'rgba(58,145,66,.15)',
          borderColor: '#3a9142',
          pointBackgroundColor: '#3a9142',
        },
        {
          label: 'Optimal Range',
          data: [80, 82, 70, 77, 85, 60],
          backgroundColor: 'rgba(176,130,86,.08)',
          borderColor: '#b08256',
          borderDash: [4, 3],
          pointBackgroundColor: '#b08256',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'top', labels: { font: { size: 10 }, boxWidth: 12 } } },
      scales: {
        r: {
          min: 0, max: 100,
          ticks: { font: { size: 9 }, stepSize: 25 },
          pointLabels: { font: { size: 10 } },
        },
      },
    },
  });
}

// ── History Table ────────────────────────────────────────
async function loadPlantingHistory() {
  const tbody = document.getElementById('historyTableBody');
  if (!tbody) return;

  const history = await fetchPlantingHistory();
  if (!history?.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--clr-text-muted);padding:32px">No history yet. Submit your first recommendation above.</td></tr>';
    return;
  }

  tbody.innerHTML = history.map(h => {
    const badgeClass = h.status === 'OPTIMAL' ? 'badge-green' : 'badge-warning';
    return `
      <tr>
        <td>${formatDate(h.date)}</td>
        <td><strong>${h.crop_type}</strong></td>
        <td>${h.location}</td>
        <td>${h.window_label}</td>
        <td>
          <div style="display:flex;align-items:center;gap:8px">
            <div style="flex:1;background:var(--clr-border);border-radius:4px;height:6px">
              <div style="width:${h.confidence}%;background:var(--clr-green-500);height:100%;border-radius:4px"></div>
            </div>
            <span style="font-size:0.8rem;white-space:nowrap">${h.confidence}%</span>
          </div>
        </td>
        <td><span class="badge ${badgeClass}">${h.status}</span></td>
      </tr>`;
  }).join('');
}

// ── Helpers ──────────────────────────────────────────────
function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}
function capitalise(s) {
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
}
