/* =========================================================
   AgroAI — main.js
   Shared utilities, navbar, sidebar, auth guards
   ========================================================= */

'use strict';

// ── Config ──────────────────────────────────────────────
function resolveApiBase() {
  const savedBase = localStorage.getItem('agroai_api_base');
  if (savedBase) return savedBase;

  if (window.__AGROAI_CONFIG__ && window.__AGROAI_CONFIG__.API_BASE) {
    return window.__AGROAI_CONFIG__.API_BASE;
  }

  if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    return 'http://localhost:8000';
  }

  return 'https://your-render-service.onrender.com';
}

const CONFIG = {
  API_BASE: resolveApiBase(),
  TOKEN_KEY: 'agroai_token',
  USER_KEY:  'agroai_user',
};

// ── API Helper ───────────────────────────────────────────
const api = {
  async request(method, path, body = null) {
    const token = localStorage.getItem(CONFIG.TOKEN_KEY);
    const headers = { 'Content-Type': 'application/json' };
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const opts = { method, headers };
    if (body) opts.body = JSON.stringify(body);

    try {
      const res = await fetch(`${CONFIG.API_BASE}${path}`, opts);
      if (res.status === 401) {
        authLogout();
        return null;
      }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Request failed');
      return data;
    } catch (err) {
      console.error(`[AgroAI API] ${method} ${path}:`, err.message);
      throw err;
    }
  },
  get:    (path)        => api.request('GET', path),
  post:   (path, body)  => api.request('POST', path, body),
  put:    (path, body)  => api.request('PUT', path, body),
  delete: (path)        => api.request('DELETE', path),
};

// ── Auth Helpers ─────────────────────────────────────────
function getToken()   { return localStorage.getItem(CONFIG.TOKEN_KEY); }
function getUser()    { const u = localStorage.getItem(CONFIG.USER_KEY); return u ? JSON.parse(u) : null; }
function isLoggedIn() { return !!getToken(); }

function authLogout() {
  localStorage.removeItem(CONFIG.TOKEN_KEY);
  localStorage.removeItem(CONFIG.USER_KEY);
  window.location.href = '../pages/login.html';
}
window.handleLogout = authLogout;

// Guard: redirect unauthenticated users to login
function requireAuth() {
  if (!isLoggedIn()) {
    window.location.href = '../pages/login.html';
  }
}

// ── Navbar Scroll Effect ─────────────────────────────────
(function initNavbar() {
  const navbar = document.getElementById('navbar');
  if (!navbar) return;
  const onScroll = () => {
    navbar.classList.toggle('scrolled', window.scrollY > 40);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile toggle
  const toggle = document.getElementById('navToggle');
  const links  = document.getElementById('navLinks');
  if (toggle && links) {
    toggle.addEventListener('click', () => {
      const open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
    // Close on link click
    links.querySelectorAll('a').forEach(a => {
      a.addEventListener('click', () => links.classList.remove('open'));
    });
  }
})();

// ── Sidebar (Dashboard) ──────────────────────────────────
(function initSidebar() {
  const sidebar  = document.getElementById('sidebar');
  const overlay  = document.getElementById('sidebarOverlay');
  const toggleBtn= document.getElementById('sidebarToggle');
  if (!sidebar || !overlay) return;

  const openSidebar = () => {
    sidebar.classList.add('open');
    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
  };
  const closeSidebar = () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
    document.body.style.overflow = '';
  };

  if (toggleBtn) toggleBtn.addEventListener('click', openSidebar);
  overlay.addEventListener('click', closeSidebar);
})();

// ── Populate User Info in Sidebar ───────────────────────
function populateSidebarUser() {
  const user = getUser();
  if (!user) return;
  const nameEl   = document.getElementById('sidebarName');
  const roleEl   = document.getElementById('sidebarRole');
  const avatarEl = document.getElementById('sidebarAvatar');
  if (nameEl)   nameEl.textContent   = `${user.first_name} ${user.last_name.charAt(0)}.`;
  if (roleEl)   roleEl.textContent   = formatRole(user.farmer_type);
  if (avatarEl) avatarEl.textContent = `${user.first_name.charAt(0)}${user.last_name.charAt(0)}`;
}

function formatRole(role) {
  const map = {
    smallholder: 'Smallholder Farmer',
    commercial:  'Commercial Farmer',
    extension:   'Extension Officer',
    researcher:  'Researcher',
  };
  return map[role] || role || 'Farmer';
}

// ── Date Helpers ─────────────────────────────────────────
function formatDate(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-ZM', { day: 'numeric', month: 'short', year: 'numeric' });
}

function todayString() {
  const d = new Date();
  return d.toLocaleDateString('en-ZM', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
  });
}

function greetingByTime() {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 17) return 'Good afternoon';
  return 'Good evening';
}

// ── Smooth Scroll for Anchor Links ──────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});

// ── Utility: show/hide spinner on button ────────────────
function setButtonLoading(btn, loading, originalHTML) {
  if (loading) {
    btn.disabled = true;
    btn.dataset.originalHtml = btn.innerHTML;
    btn.innerHTML = '<span class="spinner"></span> Loading…';
  } else {
    btn.disabled = false;
    btn.innerHTML = originalHTML || btn.dataset.originalHtml || btn.innerHTML;
  }
}

// ── Utility: show inline alert ───────────────────────────
function showAlert(elId, msgId, type, message) {
  const el  = document.getElementById(elId);
  const msg = document.getElementById(msgId);
  if (!el) return;
  el.className = `auth-alert alert-${type} visible`;
  if (msg) msg.textContent = message;
}
function hideAlert(elId) {
  const el = document.getElementById(elId);
  if (el) el.classList.remove('visible');
}

// ── Expose Globals ───────────────────────────────────────
window.api            = api;
window.getToken       = getToken;
window.getUser        = getUser;
window.isLoggedIn     = isLoggedIn;
window.requireAuth    = requireAuth;
window.populateSidebarUser = populateSidebarUser;
window.formatDate     = formatDate;
window.todayString    = todayString;
window.greetingByTime = greetingByTime;
window.setButtonLoading = setButtonLoading;
window.showAlert      = showAlert;
window.hideAlert      = hideAlert;
window.CONFIG         = CONFIG;
