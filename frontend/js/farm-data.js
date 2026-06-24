/* =========================================================
   AgroAI — farm-data.js
   Farm records page logic
   ========================================================= */

'use strict';

let allRecords = [];

document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  populateSidebarUser();
  await loadFarmRecords();

  const form = document.getElementById('addRecordForm');
  if (form) form.addEventListener('submit', handleAddRecord);
});

async function loadFarmRecords() {
  const records = await fetchFarmRecords();
  allRecords = records || [];
  renderStats(allRecords);
  renderTable(allRecords);
}

// ── Stats ────────────────────────────────────────────────
function renderStats(records) {
  const active    = records.filter(r => r.status === 'active');
  const totalArea = records.reduce((s, r) => s + (r.area_ha || r.area || 0), 0);
  const yields    = records.map(r => r.predicted_yield).filter(Boolean);
  const avgYield  = yields.length ? Math.round(yields.reduce((a,b) => a+b, 0) / yields.length) : 0;

  setText('statTotalPlots', records.length);
  setText('statTotalArea',  `${totalArea.toFixed(1)} ha`);
  setText('statAvgYield',   avgYield ? `${avgYield.toLocaleString()} kg/ha` : '—');
  setText('statActivePlots',active.length);
}

// ── Table ────────────────────────────────────────────────
function renderTable(records) {
  const tbody = document.getElementById('farmTableBody');
  if (!tbody) return;

  if (!records.length) {
    tbody.innerHTML = `<tr><td colspan="8">
      <div class="empty-state" style="padding:40px">
        <i class="fa-solid fa-tractor"></i>
        <h3>No farm records yet</h3>
        <p>Click "Add Record" to log your first plot.</p>
      </div>
    </td></tr>`;
    return;
  }

  tbody.innerHTML = records.map(r => {
    const statusCls = r.status === 'active' ? 'badge-green' : 'badge-earth';
    const area = r.area_ha ?? r.area ?? '—';
    const planted = r.planting_date || r.planted;
    return `
      <tr data-crop="${(r.crop||'').toLowerCase()}" data-status="${r.status}">
        <td><strong>${r.crop}</strong></td>
        <td>${r.plot_name || r.plot || '<span style="color:var(--clr-text-muted)">—</span>'}</td>
        <td>${area} ha</td>
        <td>${planted ? formatDate(planted) : '<span style="color:var(--clr-text-muted)">Not set</span>'}</td>
        <td>${r.predicted_yield ? `${r.predicted_yield.toLocaleString()} kg/ha` : '<span style="color:var(--clr-text-muted)">—</span>'}</td>
        <td>${r.actual_yield ? `${r.actual_yield.toLocaleString()} kg/ha` : '<span style="color:var(--clr-text-muted)">—</span>'}</td>
        <td><span class="badge ${statusCls}">${r.status}</span></td>
        <td>
          <div style="display:flex;gap:6px">
            <button class="btn btn-secondary" style="font-size:0.75rem;padding:5px 10px"
              title="Get yield prediction" onclick="location.href='yield.html'">
              <i class="fa-solid fa-chart-line"></i>
            </button>
            <button class="btn btn-secondary" style="font-size:0.75rem;padding:5px 10px"
              title="Delete" onclick="confirmDelete(${r.id})" style="color:#c0392b">
              <i class="fa-solid fa-trash-can"></i>
            </button>
          </div>
        </td>
      </tr>`;
  }).join('');
}

// ── Filter ───────────────────────────────────────────────
window.filterRecords = function(searchVal) {
  const search = (searchVal ?? document.getElementById('searchInput')?.value ?? '').toLowerCase();
  const status = document.getElementById('statusFilter')?.value ?? '';
  const filtered = allRecords.filter(r => {
    const matchCrop   = !search || (r.crop||'').toLowerCase().includes(search);
    const matchStatus = !status || r.status === status;
    return matchCrop && matchStatus;
  });
  renderTable(filtered);
};

// ── Add Record Modal ─────────────────────────────────────
window.openAddModal  = () => document.getElementById('addModal')?.classList.add('open');
window.closeAddModal = () => document.getElementById('addModal')?.classList.remove('open');

async function handleAddRecord(e) {
  e.preventDefault();
  const btn = document.getElementById('addRecordBtn');
  const crop = document.getElementById('rCrop').value;
  const area = parseFloat(document.getElementById('rArea').value);
  if (!crop || !area) { alert('Please fill in crop and area.'); return; }

  setButtonLoading(btn, true);
  const payload = {
    crop:          crop,
    area_ha:       area,
    plot_name:     document.getElementById('rPlot').value || null,
    planting_date: document.getElementById('rDate').value || null,
    notes:         document.getElementById('rNotes').value || null,
  };

  try {
    await createFarmRecord(payload);
    closeAddModal();
    document.getElementById('addRecordForm').reset();
    await loadFarmRecords();
  } catch (err) {
    // Demo: add locally
    const mockRecord = {
      id: Date.now(),
      crop: payload.crop,
      area_ha: payload.area_ha,
      area: payload.area_ha,
      plot_name: payload.plot_name,
      planting_date: payload.planting_date,
      predicted_yield: null,
      actual_yield: null,
      status: 'active',
    };
    allRecords.unshift(mockRecord);
    closeAddModal();
    document.getElementById('addRecordForm').reset();
    renderStats(allRecords);
    renderTable(allRecords);
  } finally {
    setButtonLoading(btn, false);
  }
}

window.confirmDelete = (id) => {
  if (!confirm('Delete this farm record? This cannot be undone.')) return;
  allRecords = allRecords.filter(r => r.id !== id);
  try { api.delete(`/farm-data/records/${id}`); } catch {}
  renderStats(allRecords);
  renderTable(allRecords);
};

function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}
