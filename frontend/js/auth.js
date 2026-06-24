/* =========================================================
   AgroAI — auth.js
   Login and registration page logic
   ========================================================= */

'use strict';

// ── LOGIN PAGE ────────────────────────────────────────────
function initLoginPage() {
  // Redirect if already logged in
  if (isLoggedIn()) {
    window.location.href = 'dashboard.html';
    return;
  }

  // Password toggle
  const toggleBtn  = document.getElementById('togglePw');
  const toggleIcon = document.getElementById('togglePwIcon');
  const pwField    = document.getElementById('password');
  if (toggleBtn && pwField) {
    toggleBtn.addEventListener('click', () => {
      const isText = pwField.type === 'text';
      pwField.type = isText ? 'password' : 'text';
      toggleIcon.className = isText ? 'fa-solid fa-eye' : 'fa-solid fa-eye-slash';
    });
  }

  // Form submission
  const form = document.getElementById('loginForm');
  if (!form) return;
  form.addEventListener('submit', handleLogin);
}

async function handleLogin(e) {
  e.preventDefault();
  hideAlert('loginAlert');

  const email    = document.getElementById('email');
  const password = document.getElementById('password');
  const btn      = document.getElementById('loginBtn');
  let valid = true;

  // Validate
  if (!email.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    document.getElementById('emailErr').classList.add('visible');
    email.classList.add('is-error');
    valid = false;
  } else {
    document.getElementById('emailErr').classList.remove('visible');
    email.classList.remove('is-error');
  }
  if (!password.value) {
    document.getElementById('passwordErr').classList.add('visible');
    password.classList.add('is-error');
    valid = false;
  } else {
    document.getElementById('passwordErr').classList.remove('visible');
    password.classList.remove('is-error');
  }
  if (!valid) return;

  setButtonLoading(btn, true);

  try {
    // FastAPI OAuth2 password flow expects form-encoded data
    const formData = new URLSearchParams();
    formData.append('username', email.value);
    formData.append('password', password.value);

    const res = await fetch(`${CONFIG.API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: formData,
    });
    const data = await res.json();

    if (!res.ok) {
      showAlert('loginAlert', 'loginAlertMsg', 'error',
        data.detail || 'Invalid email or password. Please try again.');
      setButtonLoading(btn, false);
      return;
    }

    // Persist token + user
    localStorage.setItem(CONFIG.TOKEN_KEY, data.access_token);
    localStorage.setItem(CONFIG.USER_KEY,  JSON.stringify(data.user));

    // Redirect to dashboard
    window.location.href = 'dashboard.html';

  } catch (err) {
    // Demo fallback when backend is offline
    if (_demoLogin(email.value, password.value)) return;
    showAlert('loginAlert', 'loginAlertMsg', 'error',
      'Unable to connect to the server. Please try again.');
    setButtonLoading(btn, false);
  }
}

/** Demo/offline fallback — remove in production */
function _demoLogin(email, password) {
  if (email === 'demo@agroai.zm' && password === 'demo1234') {
    const mockUser = {
      id: 1,
      first_name: 'Collins',
      last_name:  'Munshya',
      email:      'demo@agroai.zm',
      farmer_type:'smallholder',
      region:     'Lusaka',
    };
    localStorage.setItem(CONFIG.TOKEN_KEY, 'demo_token_abc123');
    localStorage.setItem(CONFIG.USER_KEY,  JSON.stringify(mockUser));
    window.location.href = 'dashboard.html';
    return true;
  }
  return false;
}


// ── REGISTER PAGE ─────────────────────────────────────────
function initRegisterPage() {
  if (isLoggedIn()) {
    window.location.href = 'dashboard.html';
    return;
  }

  // Password toggle
  const toggleBtn  = document.getElementById('toggleRegPw');
  const toggleIcon = document.getElementById('toggleRegPwIcon');
  const pwField    = document.getElementById('regPassword');

  if (toggleBtn && pwField) {
    toggleBtn.addEventListener('click', () => {
      const isText = pwField.type === 'text';
      pwField.type = isText ? 'password' : 'text';
      toggleIcon.className = isText ? 'fa-solid fa-eye' : 'fa-solid fa-eye-slash';
    });
  }

  // Password strength meter
  if (pwField) {
    pwField.addEventListener('input', () => {
      updatePasswordStrength(pwField.value);
    });
  }

  // Form submission
  const form = document.getElementById('registerForm');
  if (form) form.addEventListener('submit', handleRegister);
}

function updatePasswordStrength(pw) {
  const fill  = document.getElementById('pwStrengthFill');
  const label = document.getElementById('pwStrengthLabel');
  if (!fill || !label) return;

  let score = 0;
  if (pw.length >= 8)              score++;
  if (/[A-Z]/.test(pw))            score++;
  if (/[0-9]/.test(pw))            score++;
  if (/[^A-Za-z0-9]/.test(pw))     score++;

  const levels = ['', 'weak', 'fair', 'good', 'strong'];
  const texts  = [
    'Enter a password with at least 8 characters.',
    'Weak — add uppercase letters and numbers.',
    'Fair — try adding a special character.',
    'Good — almost there!',
    'Strong password.',
  ];

  fill.className  = `pw-strength-fill ${levels[score]}`;
  label.textContent = texts[score];
  label.style.color = ['','#e74c3c','#f39c12','#b7950b','var(--clr-green-600)'][score];
}

async function handleRegister(e) {
  e.preventDefault();
  hideAlert('registerAlert');
  hideAlert('successAlert');

  const fields = {
    firstName:       document.getElementById('firstName'),
    lastName:        document.getElementById('lastName'),
    regEmail:        document.getElementById('regEmail'),
    region:          document.getElementById('region'),
    farmerType:      document.getElementById('farmerType'),
    regPassword:     document.getElementById('regPassword'),
    confirmPassword: document.getElementById('confirmPassword'),
    agreeTerms:      document.getElementById('agreeTerms'),
  };
  const btn = document.getElementById('registerBtn');
  let valid = true;

  // Validate first name
  if (!fields.firstName.value.trim()) {
    showFieldError('firstNameErr', fields.firstName); valid = false;
  } else clearFieldError('firstNameErr', fields.firstName);

  // Validate last name
  if (!fields.lastName.value.trim()) {
    showFieldError('lastNameErr', fields.lastName); valid = false;
  } else clearFieldError('lastNameErr', fields.lastName);

  // Validate email
  if (!fields.regEmail.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fields.regEmail.value)) {
    showFieldError('regEmailErr', fields.regEmail); valid = false;
  } else clearFieldError('regEmailErr', fields.regEmail);

  // Validate region
  if (!fields.region.value) {
    showFieldError('regionErr', fields.region); valid = false;
  } else clearFieldError('regionErr', fields.region);

  // Validate farmer type
  if (!fields.farmerType.value) {
    showFieldError('farmerTypeErr', fields.farmerType); valid = false;
  } else clearFieldError('farmerTypeErr', fields.farmerType);

  // Validate password length
  if (!fields.regPassword.value || fields.regPassword.value.length < 8) {
    showFieldError('regPasswordErr', fields.regPassword); valid = false;
  } else clearFieldError('regPasswordErr', fields.regPassword);

  // Validate password match
  if (fields.confirmPassword.value !== fields.regPassword.value) {
    showFieldError('confirmPasswordErr', fields.confirmPassword); valid = false;
  } else clearFieldError('confirmPasswordErr', fields.confirmPassword);

  // Validate terms
  if (!fields.agreeTerms.checked) {
    document.getElementById('termsErr').classList.add('visible'); valid = false;
  } else {
    document.getElementById('termsErr').classList.remove('visible');
  }

  if (!valid) return;

  setButtonLoading(btn, true);

  const payload = {
    first_name:  fields.firstName.value.trim(),
    last_name:   fields.lastName.value.trim(),
    email:       fields.regEmail.value.trim(),
    phone:       document.getElementById('phone').value.trim() || null,
    region:      fields.region.value,
    farmer_type: fields.farmerType.value,
    password:    fields.regPassword.value,
    sms_opt_in:  document.getElementById('smsOptIn').checked,
  };

  try {
    const data = await api.post('/auth/register', payload);

    // Auto-login after registration
    localStorage.setItem(CONFIG.TOKEN_KEY, data.access_token);
    localStorage.setItem(CONFIG.USER_KEY,  JSON.stringify(data.user));

    // Show success then redirect
    const successEl = document.getElementById('successAlert');
    if (successEl) successEl.classList.add('visible');
    setButtonLoading(btn, false);
    setTimeout(() => { window.location.href = 'dashboard.html'; }, 1800);

  } catch (err) {
    showAlert('registerAlert', 'registerAlertMsg', 'error',
      err.message || 'Registration failed. That email may already be in use.');
    setButtonLoading(btn, false);
  }
}

function showFieldError(errId, input) {
  const el = document.getElementById(errId);
  if (el) el.classList.add('visible');
  if (input) input.classList.add('is-error');
}
function clearFieldError(errId, input) {
  const el = document.getElementById(errId);
  if (el) el.classList.remove('visible');
  if (input) input.classList.remove('is-error');
}

// Expose
window.initLoginPage    = initLoginPage;
window.initRegisterPage = initRegisterPage;
