/* =========================================================
   AgroAI — dashboard.js
   Dashboard page: stats, charts, weather, records
   ========================================================= */

'use strict';

let yieldChartInstance    = null;
let rainfallChartInstance = null;

document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  populateSidebarUser();
  setTopbarDate();

  // Load all dashboard data in parallel
  const [summary, weather, forecast, records, notifications] = await Promise.all([
    fetchDashboardSummary(),
    fetchWeather(getUserRegion()),
    fetchForecast(getUserRegion()),
    fetchFarmRecords(),
    fetchNotifications(),
  ]);

  populateStats(summary);
  populateWeatherWidget(weather);
  renderYieldChart(summary);
  renderRainfallChart(forecast);
  renderPlantingRecs();
  renderFarmRecords(records);
  setNotificationBadge(notifications);
});

// ── Topbar date ──────────────────────────────────────────
function setTopbarDate() {
  const user  = getUser();
  const nameEl= document.getElementById('topbarName');
  const dateEl= document.getElementById('topbarDate');
  if (nameEl && user) nameEl.textContent = user.first_name;
  if (dateEl) dateEl.textContent = `${greetingByTime()} · ${todayString()}`;
}

function getUserRegion() {
  const user = getUser();
  return user?.region || 'Lusaka';
}

// ── Stats ────────────────────────────────────────────────
function populateStats(s) {
  setText('statYield',        s.predicted_yield?.toLocaleString() || '—');
  setText('statYieldChange',  s.yield_change || '');
  setText('statPlanting',     s.days_to_planting ?? '—');
  setText('statPlantingNote', `Window: ${s.planting_window || '—'}`);
  setText('statRainfall',     s.monthly_rainfall ?? '—');
  setText('statRainfallChange', s.rainfall_change || '');
  setText('statTemp',         `${s.temperature ?? '—'}°`);
  setText('statTempNote',     s.weather_description || '');
}

// ── Weather Widget ───────────────────────────────────────
function populateWeatherWidget(w) {
  if (!w) return;
  setText('wLocation', `${w.location}, Zambia`);
  setText('wTemp',     `${w.temperature}°C`);
  setText('wDesc',     w.description || '');
  setText('wHumidity', `${w.humidity}%`);
  setText('wWind',     `${w.wind_speed} km/h`);
  setText('wRain',     `${w.rainfall_today}mm`);

  const iconMap = {
    sun:        'fa-sun',
    'cloud-sun':'fa-cloud-sun',
    cloud:      'fa-cloud',
    'cloud-rain':'fa-cloud-rain',
    'cloud-bolt':'fa-cloud-bolt',
  };
  const iconEl = document.getElementById('wIcon');
  if (iconEl) iconEl.innerHTML = `<i class="fa-solid ${iconMap[w.icon] || 'fa-cloud-sun'}"></i>`;
}

window.refreshWeather = async () => {
  const btn = document.querySelector('[onclick="refreshWeather()"]');
  if (btn) btn.classList.add('fa-spin');
  const w = await fetchWeather(getUserRegion());
  populateWeatherWidget(w);
  if (btn) btn.classList.remove('fa-spin');
};

// ── Yield Chart ──────────────────────────────────────────
function renderYieldChart(summary) {
  const ctx = document.getElementById('yieldChart');
  if (!ctx) return;

  const labels = ['Jul','Aug','Sep','Oct','Nov','Dec','Jan','Feb'];
  const predicted = [1800, 1950, 2100, 2300, 2500, 2700, 2840, summary.predicted_yield || 2840];
  const historical= [1700, 1800, 1950, 2100, 2200, 2400, 2540, 2600];

  if (yieldChartInstance) yieldChartInstance.destroy();
  yieldChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'AI Predicted Yield (kg/ha)',
          data: predicted,
          borderColor: '#3a9142',
          backgroundColor: 'rgba(58,145,66,.10)',
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointBackgroundColor: '#3a9142',
        },
        {
          label: 'Historical Average',
          data: historical,
          borderColor: '#b08256',
          borderDash: [5, 4],
          backgroundColor: 'transparent',
          tension: 0.4,
          pointRadius: 3,
          pointBackgroundColor: '#b08256',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2.2,
      plugins: {
        legend: { position: 'top', labels: { font: { size: 11 }, boxWidth: 14 } },
        tooltip: { mode: 'index', intersect: false },
      },
      scales: {
        x: { grid: { color: 'rgba(0,0,0,.04)' }, ticks: { font: { size: 11 } } },
        y: {
          grid: { color: 'rgba(0,0,0,.04)' },
          ticks: { font: { size: 11 }, callback: v => `${v.toLocaleString()} kg` },
        },
      },
    },
  });
}

window.updateYieldChart = function(filter) {
  // Re-render with different data based on filter
  const summary = { predicted_yield: 2840 };
  renderYieldChart(summary);
};

// ── Rainfall Chart ───────────────────────────────────────
function renderRainfallChart(forecast) {
  const ctx = document.getElementById('rainfallChart');
  if (!ctx) return;
  if (!forecast?.daily) return;

  if (rainfallChartInstance) rainfallChartInstance.destroy();
  rainfallChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: forecast.daily.map(d => d.day),
      datasets: [{
        label: 'Rainfall (mm)',
        data: forecast.daily.map(d => d.rainfall),
        backgroundColor: 'rgba(30,107,138,.6)',
        borderColor: 'rgba(30,107,138,.9)',
        borderWidth: 1,
        borderRadius: 4,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2.2,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: c => `${c.raw} mm` } },
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 10 } } },
        y: {
          grid: { color: 'rgba(0,0,0,.04)' },
          ticks: { font: { size: 10 }, callback: v => `${v}mm` },
        },
      },
    },
  });
}

// ── Planting Recommendations ─────────────────────────────
async function renderPlantingRecs() {
  const container = document.getElementById('plantingRecs');
  if (!container) return;

  const user = getUser();
  const region = user?.region || 'Lusaka';

  // Get recs for common Zambian crops
  const recs = await Promise.all(
    ['maize', 'soybeans'].map(crop =>
      fetchPlantingRecommendation({ crop_type: crop, location: region })
    )
  );

  container.innerHTML = recs.map(r => {
    const statusClass = r.status === 'OPTIMAL' ? 'rc-optimal' : r.status === 'CAUTION' ? 'rc-caution' : 'rc-alert';
    const badgeClass  = r.status === 'OPTIMAL' ? 'badge-green' : 'badge-warning';
    return `
      <div class="recommendation-card ${statusClass}" style="margin-bottom:16px">
        <div class="rc-header">
          <div>
            <div class="rc-crop">${capitalise(r.crop_type)} — ${r.location}</div>
            <div class="rc-window">
              <i class="fa-solid fa-calendar-range"></i>
              Optimal Window: <strong>${r.window_label}</strong>
            </div>
          </div>
          <span class="badge ${badgeClass}">${r.status}</span>
        </div>
        <p class="rc-body">${r.advice}</p>
        <div class="rc-meta">
          <div class="rc-meta-item"><i class="fa-solid fa-thermometer-half"></i><span>Avg ${r.avg_temp}°C</span></div>
          <div class="rc-meta-item"><i class="fa-solid fa-droplet"></i><span>${r.expected_rainfall}mm expected</span></div>
          <div class="rc-meta-item"><i class="fa-solid fa-circle-check"></i><span>${r.confidence}% confidence</span></div>
        </div>
      </div>`;
  }).join('');
}

// ── Farm Records Table ───────────────────────────────────
function renderFarmRecords(records) {
  const tbody = document.getElementById('farmRecordsBody');
  if (!tbody || !records?.length) return;

  tbody.innerHTML = records.map(r => {
    const statusBadge = r.status === 'active'
      ? '<span class="badge badge-green">Active</span>'
      : '<span class="badge badge-earth">Harvested</span>';
    return `
      <tr>
        <td><strong>${r.crop}</strong></td>
        <td>${r.area} ha</td>
        <td>${formatDate(r.planted)}</td>
        <td>${r.predicted_yield?.toLocaleString()} kg/ha</td>
        <td>${statusBadge}</td>
        <td>
          <button class="btn btn-secondary" style="font-size:0.78rem;padding:5px 12px"
            onclick="location.href='yield.html'">
            <i class="fa-solid fa-eye"></i>
          </button>
        </td>
      </tr>`;
  }).join('');
}

// ── Notification Badge ───────────────────────────────────
function setNotificationBadge(notifications) {
  const unread = notifications?.filter(n => n.unread).length || 0;
  const dot = document.querySelector('.notif-dot');
  if (dot) dot.style.display = unread > 0 ? 'block' : 'none';
  // Update sidebar badge
  const sidebarBadge = document.querySelector('.sidebar-nav .badge-green');
  if (sidebarBadge) sidebarBadge.textContent = unread;
}

// ── Helpers ──────────────────────────────────────────────
function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}
function capitalise(s) {
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
}
