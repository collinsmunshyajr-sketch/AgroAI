/* =========================================================
   AgroAI — api.js
   Centralised API calls to FastAPI backend
   ========================================================= */

'use strict';

// ── Weather ──────────────────────────────────────────────
async function fetchWeather(location) {
  try {
    return await api.get(`/weather/current?location=${encodeURIComponent(location)}`);
  } catch {
    return _mockWeather(location);
  }
}

async function fetchForecast(location) {
  try {
    return await api.get(`/weather/forecast?location=${encodeURIComponent(location)}`);
  } catch {
    return _mockForecast();
  }
}

// ── Planting Recommendations ─────────────────────────────
async function fetchPlantingRecommendation(params) {
  try {
    return await api.post('/recommendations/planting', params);
  } catch {
    return _mockPlantingRec(params);
  }
}

async function fetchPlantingHistory() {
  try {
    return await api.get('/recommendations/planting/history');
  } catch {
    return _mockPlantingHistory();
  }
}

// ── Yield Prediction ─────────────────────────────────────
async function fetchYieldPrediction(params) {
  try {
    return await api.post('/predictions/yield', params);
  } catch {
    return _mockYieldPrediction(params);
  }
}

async function fetchYieldHistory() {
  try {
    return await api.get('/predictions/yield/history');
  } catch {
    return _mockYieldHistory();
  }
}

// ── Farm Records ─────────────────────────────────────────
async function fetchFarmRecords() {
  try {
    return await api.get('/farm-data/records');
  } catch {
    return _mockFarmRecords();
  }
}

async function createFarmRecord(data) {
  return api.post('/farm-data/records', data);
}

// ── Dashboard Summary ────────────────────────────────────
async function fetchDashboardSummary() {
  try {
    return await api.get('/dashboard/summary');
  } catch {
    return _mockDashboardSummary();
  }
}

// ── Notifications ─────────────────────────────────────────
async function fetchNotifications() {
  try {
    return await api.get('/notifications');
  } catch {
    return _mockNotifications();
  }
}

// ── Soil Data ─────────────────────────────────────────────
async function fetchSoilRecords() {
  try {
    return await api.get('/farm-data/soil');
  } catch {
    return _mockSoilRecords();
  }
}

// ═══════════════════════════════════════════════════════════
// MOCK DATA — used when backend is offline (development/demo)
// ═══════════════════════════════════════════════════════════

function _mockWeather(location) {
  const conditions = [
    { description: 'Partly Cloudy', icon: 'cloud-sun' },
    { description: 'Sunny',         icon: 'sun' },
    { description: 'Light Showers', icon: 'cloud-rain' },
    { description: 'Overcast',      icon: 'cloud' },
  ];
  const cond = conditions[Math.floor(Math.random() * conditions.length)];
  return {
    location: location || 'Lusaka',
    temperature: Math.round(20 + Math.random() * 10),
    feels_like:  Math.round(18 + Math.random() * 10),
    humidity:    Math.round(55 + Math.random() * 30),
    wind_speed:  Math.round(8 + Math.random() * 15),
    rainfall_today: +(Math.random() * 8).toFixed(1),
    description: cond.description,
    icon: cond.icon,
    uv_index: Math.round(4 + Math.random() * 5),
  };
}

function _mockForecast() {
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const today = new Date().getDay();
  return {
    daily: days.map((_, i) => ({
      day:     days[(today + i) % 7],
      high:    Math.round(24 + Math.random() * 8),
      low:     Math.round(14 + Math.random() * 6),
      rainfall: +(Math.random() * 12).toFixed(1),
      icon:    Math.random() > 0.5 ? 'cloud-rain' : 'sun',
    })),
  };
}

function _mockPlantingRec(params) {
  const crop   = params.crop_type || 'maize';
  const region = params.location  || 'Lusaka';
  const today  = new Date();
  const start  = new Date(today.getTime() + (5  + Math.floor(Math.random() * 5))  * 86400000);
  const end    = new Date(today.getTime() + (15 + Math.floor(Math.random() * 10)) * 86400000);

  const fmt = d => d.toLocaleDateString('en-ZM', { day: 'numeric', month: 'short', year: 'numeric' });

  return {
    crop_type:       crop,
    location:        region,
    window_start:    start.toISOString().split('T')[0],
    window_end:      end.toISOString().split('T')[0],
    window_label:    `${fmt(start)} – ${fmt(end)}`,
    status:          'OPTIMAL',
    confidence:      Math.round(78 + Math.random() * 16),
    avg_temp:        +(22 + Math.random() * 4).toFixed(1),
    expected_rainfall: Math.round(40 + Math.random() * 30),
    soil_type:       params.soil_type || 'Loam',
    soil_ph:         params.soil_ph   || 6.2,
    gdd_forecast:    Math.round(480 + Math.random() * 80),
    advice: `Based on current forecasts and historical onset data for ${region}, this is an optimal window to plant ${crop}. Soil moisture levels are adequate and temperatures fall within the ideal germination range. Ensure seeds are treated before planting.`,
  };
}

function _mockPlantingHistory() {
  const crops   = ['Maize', 'Soybeans', 'Groundnuts', 'Sunflower'];
  const regions = ['Lusaka', 'Copperbelt', 'Eastern', 'Southern'];
  const statuses= ['OPTIMAL', 'CAUTION', 'OPTIMAL', 'OPTIMAL'];
  return Array.from({ length: 6 }, (_, i) => ({
    id:          i + 1,
    date:        new Date(Date.now() - i * 7 * 86400000).toISOString().split('T')[0],
    crop_type:   crops[i % crops.length],
    location:    regions[i % regions.length],
    window_label:`Nov ${10 + i} – Nov ${20 + i}, 2025`,
    confidence:  Math.round(72 + Math.random() * 20),
    status:      statuses[i % statuses.length],
  }));
}

function _mockYieldPrediction(params) {
  const baselines = { maize: 2800, soybeans: 1600, groundnuts: 1200, sunflower: 1800, cotton: 1400, cassava: 12000 };
  const crop  = params.crop_type || 'maize';
  const base  = baselines[crop] || 2000;
  const kgHa  = Math.round(base * (0.75 + Math.random() * 0.45));
  const area  = parseFloat(params.farm_size) || 1;
  const total = Math.round(kgHa * area);
  const conf  = Math.round(78 + Math.random() * 14);

  return {
    crop_type:        crop,
    region:           params.region || 'Lusaka',
    predicted_kg_ha:  kgHa,
    predicted_total:  total,
    farm_size:        area,
    confidence:       conf,
    model_r2:         0.87,
    mape:             11.3,
    rating:           kgHa > base * 0.9 ? 'ABOVE AVERAGE' : kgHa > base * 0.7 ? 'AVERAGE' : 'BELOW AVERAGE',
    feature_importance: {
      'Rainfall':      0.32,
      'Soil Moisture': 0.24,
      'Temperature':   0.18,
      'Soil pH':       0.15,
      'Fertilizer':    0.09,
      'Season':        0.02,
    },
    advice: _yieldAdvice(kgHa, base, params),
    historical_avg:  base,
    lower_bound:     Math.round(kgHa * 0.89),
    upper_bound:     Math.round(kgHa * 1.11),
  };
}

function _yieldAdvice(predicted, baseline, params) {
  const tips = [];
  if (predicted < baseline * 0.8) {
    tips.push({ icon: 'fa-solid fa-triangle-exclamation', color: '#e74c3c',
      text: 'Predicted yield is below regional average. Consider soil amendment and optimal planting timing.' });
  }
  if ((params.soil_ph < 5.5 || params.soil_ph > 7.0)) {
    tips.push({ icon: 'fa-solid fa-flask', color: '#f39c12',
      text: `Soil pH of ${params.soil_ph} may limit nutrient uptake. Apply lime (if acidic) or sulphur (if alkaline) to bring pH to 5.8–7.0.` });
  }
  if (params.fertilizer_kg_ha < 100) {
    tips.push({ icon: 'fa-solid fa-seedling', color: 'var(--clr-green-600)',
      text: 'Increasing fertilizer application to 200–300 kg/ha of compound D could significantly improve yield.' });
  }
  if (params.soil_moisture < 30) {
    tips.push({ icon: 'fa-solid fa-droplet', color: 'var(--clr-sky-600)',
      text: 'Low soil moisture detected. Ensure adequate irrigation or wait for reliable rainfall before planting.' });
  }
  if (tips.length === 0) {
    tips.push({ icon: 'fa-solid fa-circle-check', color: 'var(--clr-green-600)',
      text: 'Your inputs indicate good growing conditions. Maintain these levels and follow recommended planting dates.' });
  }
  return tips;
}

function _mockYieldHistory() {
  return Array.from({ length: 5 }, (_, i) => ({
    id:          i + 1,
    date:        new Date(Date.now() - i * 14 * 86400000).toISOString().split('T')[0],
    crop_type:   ['Maize', 'Soybeans', 'Maize', 'Groundnuts', 'Maize'][i],
    region:      'Lusaka',
    predicted:   [2640, 1520, 2890, 1180, 3010][i],
    actual:      [2510, 1600, 2750, null, null][i],
  }));
}

function _mockFarmRecords() {
  return [
    { id:1, crop:'Maize',      area:2.5, planted:'2025-11-15', predicted_yield:3100, status:'active' },
    { id:2, crop:'Soybeans',   area:1.0, planted:'2025-11-20', predicted_yield:1520, status:'active' },
    { id:3, crop:'Groundnuts', area:0.8, planted:'2025-10-05', predicted_yield:940,  status:'harvested' },
  ];
}

function _mockDashboardSummary() {
  return {
    predicted_yield:     2840,
    yield_change:        '+12% vs last season',
    days_to_planting:    8,
    planting_window:     'Nov 12–22',
    monthly_rainfall:    74,
    rainfall_change:     '+18mm above average',
    temperature:         26,
    weather_description: 'Partly cloudy, suitable for fieldwork',
  };
}

function _mockNotifications() {
  return [
    { id:1, title:'Planting Window Open',   body:'Optimal maize planting window starts in 3 days for Lusaka.', time:'2h ago',   unread:true },
    { id:2, title:'Rain Expected',          body:'7mm of rainfall forecast Wednesday–Thursday.',               time:'5h ago',   unread:true },
    { id:3, title:'Soil Moisture Alert',    body:'Soil moisture below threshold for plot B. Consider irrigation.', time:'1d ago', unread:true },
    { id:4, title:'Yield Prediction Ready', body:'Your maize yield prediction has been updated.',             time:'2d ago',   unread:false },
    { id:5, title:'Season Summary',         body:'2024/25 season report is now available.',                   time:'1w ago',   unread:false },
  ];
}

function _mockSoilRecords() {
  return [
    { id:1, plot:'Plot A', date:'2025-10-12', ph:6.1, moisture:42, nitrogen:'Medium', phosphorus:'Low',  notes:'Apply basal fertilizer' },
    { id:2, plot:'Plot B', date:'2025-10-08', ph:5.7, moisture:28, nitrogen:'Low',    phosphorus:'Low',  notes:'Lime required' },
    { id:3, plot:'Plot C', date:'2025-09-30', ph:6.6, moisture:55, nitrogen:'High',   phosphorus:'Medium', notes:'Good condition' },
  ];
}

// Expose
window.fetchWeather              = fetchWeather;
window.fetchForecast             = fetchForecast;
window.fetchPlantingRecommendation = fetchPlantingRecommendation;
window.fetchPlantingHistory      = fetchPlantingHistory;
window.fetchYieldPrediction      = fetchYieldPrediction;
window.fetchYieldHistory         = fetchYieldHistory;
window.fetchFarmRecords          = fetchFarmRecords;
window.createFarmRecord          = createFarmRecord;
window.fetchDashboardSummary     = fetchDashboardSummary;
window.fetchNotifications        = fetchNotifications;
window.fetchSoilRecords          = fetchSoilRecords;
