/* CowCare AI & Calf Care Management System — Frontend Application */

const configuredApiUrl = window.COWCARE_AI_API_URL || window.VITE_API_URL || '';
const API_URL = configuredApiUrl || (window.location.protocol === 'file:' ? 'http://127.0.0.1:8000' : window.location.origin);

const TOKEN_KEY = 'cowcare_token';
const USER_KEY = 'cowcare_user';
const THEME_KEY = 'cowcare_theme';
const LANG_KEY = 'cowcare_lang';
const SELECTED_COW_KEY = 'cowcare_selected_cow';

const I18N = {
  en: {
    brand_sub: 'DAIRY & CALF CARE',
    nav_home: 'Home',
    nav_calves: 'Calves',
    nav_milk: 'Milk Calc',
    nav_feeding: 'Feeding',
    nav_reminders: 'Reminders',
    nav_health: 'Health',
    nav_cows: 'My Cows',
    nav_history: 'History',
    nav_vet: 'Vet Help',
    nav_settings: 'Settings',
    hero_eyebrow: 'YOUR FARM HEALTH & CALF COMPANION',
    hero_title: 'Care for your herd & calves',
    hero_subtitle: 'AI skin screening, smart calf milk calculator, growth tracking, feeding logs, and health reminders in one place.',
    kpi_calves: 'Registered Calves',
    kpi_cows: 'Adult Cows',
    kpi_feeding: "Today's Feedings",
    kpi_reminders: 'Pending Reminders',
    kpi_manage_calves: 'Manage calves →',
    kpi_manage_cows: 'View herd →',
    kpi_open_feeding: 'Log feeding →',
    kpi_open_reminders: 'View reminders →',
    auth_banner_title: 'Sign in to save your farm records',
    auth_banner_desc: 'Create a free farmer account to store calf profiles, weights, feeding logs, reminders, and health records securely in the database.',
    sign_in_register: 'Sign In / Register',
    hero_card_title: 'Care starts with a closer look.',
    hero_card_desc: 'Screen cows with a quick photo and keep every calf’s milk, growth, and health on track.',
    media_check: 'AI HEALTH SCREENING',
    start_check: 'Start a health check',
    choose_photo_desc: 'Upload a clear cow photo to check for visible signs of Lumpy Skin or Foot-and-Mouth disease.',
    take_photo: 'Take Photo',
    take_photo_sub: 'Use camera or capture image',
    choose_gallery: 'Choose from Gallery',
    choose_gallery_sub: 'Select a JPG, PNG, or WEBP photo',
    open_milk_calc: 'Smart Milk Calculator',
    open_milk_calc_sub: 'Calculate daily calf milk & schedule',
    privacy_note: 'Images are analyzed securely and not shared publicly.',
    calf_age_tracker: 'CALF AGE TRACKER',
    your_calves: 'Your Calves',
    view_all_calves: 'Manage all calves →',
    recent_checks: 'RECENT CHECKS',
    recent_checks_title: 'Recent checks',
    view_history: 'View history →',
    vet_support: 'VETERINARY SUPPORT',
    need_vet: 'Need a veterinarian?',
    vet_desc: 'For urgent animal health concerns in Karnataka, call the veterinary helpline.',
    disclaimer: 'Screening aid and nutrition guidance only. Always consult a qualified veterinarian.',
  },
  kn: {
    brand_sub: 'ಹೈನುಗಾರಿಕೆ ಮತ್ತು ಕರು ಆರೈಕೆ',
    nav_home: 'ಮುಖಪುಟ',
    nav_calves: 'ಕರುಗಳು',
    nav_milk: 'ಹಾಲು ಲೆಕ್ಕ',
    nav_feeding: 'ಆಹಾರ',
    nav_reminders: 'ಜ್ಞಾಪನೆಗಳು',
    nav_health: 'ಆರೋಗ್ಯ',
    nav_cows: 'ನನ್ನ ಹಸುಗಳು',
    nav_history: 'ಇತಿಹಾಸ',
    nav_vet: 'ಪಶುವೈದ್ಯ ಸಹಾಯ',
    nav_settings: 'ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
    hero_eyebrow: 'ನಿಮ್ಮ ಡೈರಿ ಫಾರ್ಮ್ ಆರೋಗ್ಯ ಸಂಗಾತಿ',
    hero_title: 'ನಿಮ್ಮ ಹಸು ಮತ್ತು ಕರುಗಳ ಆರೈಕೆ',
    hero_subtitle: 'AI ಚರ್ಮದ ತಪಾಸಣೆ, ಕರುಗಳ ಹಾಲು ಕ್ಯಾಲ್ಕುಲೇಟರ್, ಬೆಳವಣಿಗೆ ಟ್ರ್ಯಾಕಿಂಗ್, ಆಹಾರ ದಾಖಲೆ ಮತ್ತು ಆರೋಗ್ಯ ಜ್ಞಾಪನೆಗಳು.',
    kpi_calves: 'ನೋಂದಾಯಿತ ಕರುಗಳು',
    kpi_cows: 'ದೊಡ್ಡ ಹಸುಗಳು',
    kpi_feeding: 'ಇಂದಿನ ಆಹಾರ',
    kpi_reminders: 'ಬಾಕಿ ಜ್ಞಾಪನೆಗಳು',
    kpi_manage_calves: 'ಕರುಗಳನ್ನು ನಿರ್ವಹಿಸಿ →',
    kpi_manage_cows: 'ಹಸುಗಳನ್ನು ನೋಡಿ →',
    kpi_open_feeding: 'ಆಹಾರ ದಾಖಲಿಸಿ →',
    kpi_open_reminders: 'ಜ್ಞಾಪನೆಗಳನ್ನು ನೋಡಿ →',
    auth_banner_title: 'ನಿಮ್ಮ ಫಾರ್ಮ್ ದಾಖಲೆಗಳನ್ನು ಉಳಿಸಲು ಸೈನ್ ಇನ್ ಮಾಡಿ',
    auth_banner_desc: 'ಕರುಗಳ ಪ್ರೊಫೈಲ್, ತೂಕ, ಹಾಲಿನ ಲೆಕ್ಕ ಮತ್ತು ಆರೋಗ್ಯ ದಾಖಲೆಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಉಳಿಸಲು ಖಾತೆ ತೆರೆಯಿರಿ.',
    sign_in_register: 'ಸೈನ್ ಇನ್ / ನೋಂದಣಿ',
    hero_card_title: 'ಆರೈಕೆ ಹತ್ತಿರದ ನೋಟದಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ.',
    hero_card_desc: 'ಫೋಟೋ ಮೂಲಕ ಹಸುಗಳ ಆರೋಗ್ಯ ಪರೀಕ್ಷಿಸಿ ಮತ್ತು ಕರುಗಳ ಬೆಳವಣಿಗೆಯನ್ನು ಗಮನಿಸಿ.',
    media_check: 'AI ಆರೋಗ್ಯ ತಪಾಸಣೆ',
    start_check: 'ಆರೋಗ್ಯ ತಪಾಸಣೆ ಪ್ರಾರಂಭಿಸಿ',
    choose_photo_desc: 'ಚರ್ಮದ ಗಂಟು ರೋಗ ಅಥವಾ ಕಾಲು-ಬಾಯಿ ರೋಗದ ಲಕ್ಷಣಗಳನ್ನು ಪರೀಕ್ಷಿಸಲು ಹಸುವಿನ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.',
    take_photo: 'ಫೋಟೋ ತೆಗೆಯಿರಿ',
    take_photo_sub: 'ಕ್ಯಾಮೆರಾ ಬಳಸಿ ಚಿತ್ರ ತೆಗೆಯಿರಿ',
    choose_gallery: 'ಗ್ಯಾಲರಿಯಿಂದ ಆಯ್ಕೆಮಾಡಿ',
    choose_gallery_sub: 'JPG, PNG ಅಥವಾ WEBP ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ',
    open_milk_calc: 'ಸ್ಮಾರ್ಟ್ ಹಾಲು ಕ್ಯಾಲ್ಕುಲೇಟರ್',
    open_milk_calc_sub: 'ಕರುಗಳ ದೈನಂದಿನ ಹಾಲಿನ ಪ್ರಮಾಣ ಲೆಕ್ಕಾಚಾರ',
    privacy_note: 'ಚಿತ್ರಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ವಿಶ್ಲೇಷಿಸಲಾಗುತ್ತದೆ.',
    calf_age_tracker: 'ಕರು ವಯಸ್ಸು ಟ್ರ್ಯಾಕರ್',
    your_calves: 'ನಿಮ್ಮ ಕರುಗಳು',
    view_all_calves: 'ಎಲ್ಲಾ ಕರುಗಳನ್ನು ನೋಡಿ →',
    recent_checks: 'ಇತ್ತೀಚಿನ ತಪಾಸಣೆಗಳು',
    recent_checks_title: 'ಇತ್ತೀಚಿನ ತಪಾಸಣೆಗಳು',
    view_history: 'ಇತಿಹಾಸ ನೋಡಿ →',
    vet_support: 'ಪಶುವೈದ್ಯಕೀಯ ಸಹಾಯ',
    need_vet: 'ಪಶುವೈದ್ಯರು ಬೇಕೇ?',
    vet_desc: 'ತುರ್ತು ಪ್ರಾಣಿ ಆರೋಗ್ಯ ಸಮಸ್ಯೆಗಳಿಗೆ ಕರ್ನಾಟಕ ಪಶುವೈದ್ಯ ಸಹಾಯವಾಣಿಗೆ ಕರೆ ಮಾಡಿ.',
    disclaimer: 'ಇದು ಪ್ರಾಥಮಿಕ ತಪಾಸಣೆ ಮತ್ತು ಪೋಷಣೆ ಮಾರ್ಗದರ್ಶಿ ಮಾತ್ರ. ಪಶುವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.',
  },
};

const ROUTES = {
  '/': 'home',
  '/calves': 'calves',
  '/milk-calculator': 'milk-calculator',
  '/feeding': 'feeding',
  '/reminders': 'reminders',
  '/health-records': 'health-records',
  '/my-cows': 'cows',
  '/history': 'history',
  '/vet-help': 'vet',
  '/settings': 'settings',
  '/result': 'result',
  '/auth': 'auth',
};

let state = {
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: safeJsonParse(localStorage.getItem(USER_KEY), null),
  theme: localStorage.getItem(THEME_KEY) || 'light',
  lang: localStorage.getItem(LANG_KEY) || 'en',
  selectedCowId: localStorage.getItem(SELECTED_COW_KEY) || '',
  cows: [],
  calves: [],
  screenings: [],
  feedings: [],
  reminders: [],
  healthRecords: [],
  lastFile: null,
  lastPrediction: null,
  lastMilkResult: null,
  activeCalfDetailId: null,
  pendingDelete: null,
};

function safeJsonParse(raw, fallback) {
  try {
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function escapeHtml(val) {
  return String(val ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  }[c]));
}

function todayIso() {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function getLocalStore(key) {
  return safeJsonParse(localStorage.getItem(key), []);
}

function setLocalStore(key, val) {
  localStorage.setItem(key, JSON.stringify(val));
}

async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (state.token) {
    headers.Authorization = `Bearer ${state.token}`;
  }
  const resp = await fetch(`${API_URL}${path}`, { ...options, headers });
  const contentType = resp.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    throw new Error('Backend API is not connected. Set COWCARE_AI_API_URL to your deployed FastAPI server URL.');
  }
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    if (resp.status === 401 && state.token) {
      logoutUser(false);
    }
    throw new Error(data.detail || data.message || `Request failed (${resp.status})`);
  }
  return data;
}

// ==========================================================
// THEME & LANGUAGE
// ==========================================================

function applyTheme(theme) {
  state.theme = theme === 'dark' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', state.theme);
  localStorage.setItem(THEME_KEY, state.theme);
  const btn = document.querySelector('#theme-toggle');
  if (btn) btn.textContent = state.theme === 'dark' ? '☀️' : '🌙';
}

function applyLanguage(lang) {
  state.lang = lang === 'kn' ? 'kn' : 'en';
  localStorage.setItem(LANG_KEY, state.lang);
  const dict = I18N[state.lang] || I18N.en;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) el.textContent = dict[key];
  });
  const langBtn = document.querySelector('#lang-toggle');
  if (langBtn) langBtn.textContent = state.lang === 'en' ? 'EN / ಕನ್ನಡ' : 'ಕನ್ನಡ / EN';
}

// ==========================================================
// NAVIGATION & MOBILE DRAWER
// ==========================================================

const primaryNav = document.querySelector('#primary-nav');
const menuToggle = document.querySelector('#menu-toggle');
const navBackdrop = document.querySelector('#nav-backdrop');

function closeMobileNav() {
  primaryNav?.classList.remove('open');
  if (navBackdrop) navBackdrop.hidden = true;
  menuToggle?.setAttribute('aria-expanded', 'false');
}

function openMobileNav() {
  primaryNav?.classList.add('open');
  if (navBackdrop) navBackdrop.hidden = false;
  menuToggle?.setAttribute('aria-expanded', 'true');
}

menuToggle?.addEventListener('click', () => {
  if (primaryNav?.classList.contains('open')) closeMobileNav();
  else openMobileNav();
});
navBackdrop?.addEventListener('click', closeMobileNav);

function routeFromPath(path) {
  return ROUTES[path] || 'home';
}

function pathForRoute(route) {
  const entry = Object.entries(ROUTES).find(([, val]) => val === route);
  return entry ? entry[0] : '/';
}

async function showView(target) {
  closeMobileNav();
  const viewId = `${target}-view`;
  document.querySelectorAll('.view').forEach(el => {
    el.hidden = el.id !== viewId;
  });
  const routePath = pathForRoute(target);
  document.querySelectorAll('#primary-nav a').forEach(a => {
    a.classList.toggle('active', a.getAttribute('href') === routePath);
  });
  if (window.location.pathname !== routePath) {
    history.pushState({ view: target }, '', routePath);
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });

  if (target === 'home') await loadDashboard();
  if (target === 'calves') await loadCalves();
  if (target === 'milk-calculator') await prepareMilkCalculator();
  if (target === 'feeding') await loadFeedings();
  if (target === 'reminders') await loadReminders();
  if (target === 'health-records') await loadHealthRecords();
  if (target === 'cows') await loadCows();
  if (target === 'history') await loadHistory();
  if (target === 'settings') renderSettings();
}

document.addEventListener('click', event => {
  const link = event.target.closest('a[href^="/"]');
  if (!link) return;
  const href = link.getAttribute('href');
  if (href in ROUTES) {
    event.preventDefault();
    showView(routeFromPath(href));
  }
});

window.addEventListener('popstate', () => showView(routeFromPath(window.location.pathname)));

// ==========================================================
// AUTHENTICATION
// ==========================================================

function updateAuthUI() {
  const authBtn = document.querySelector('#auth-nav-btn');
  const homeBanner = document.querySelector('#home-auth-banner');
  if (state.token && state.user) {
    if (authBtn) authBtn.textContent = state.user.name.split(' ')[0] || 'Account';
    if (homeBanner) homeBanner.hidden = true;
  } else {
    if (authBtn) authBtn.textContent = 'Sign In';
    if (homeBanner) homeBanner.hidden = false;
  }
}

function logoutUser(redirect = true) {
  state.token = '';
  state.user = null;
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
  updateAuthUI();
  if (redirect) showView('home');
}

document.querySelector('#auth-nav-btn')?.addEventListener('click', () => {
  if (state.token && state.user) showView('settings');
  else showView('auth');
});
document.querySelector('#home-signin-btn')?.addEventListener('click', () => showView('auth'));
document.querySelector('#settings-signin-btn')?.addEventListener('click', () => showView('auth'));

document.querySelector('#tab-login')?.addEventListener('click', () => {
  document.querySelector('#tab-login').classList.add('active');
  document.querySelector('#tab-register').classList.remove('active');
  document.querySelector('#login-form').hidden = false;
  document.querySelector('#register-form').hidden = true;
  document.querySelector('#auth-error').textContent = '';
});

document.querySelector('#tab-register')?.addEventListener('click', () => {
  document.querySelector('#tab-register').classList.add('active');
  document.querySelector('#tab-login').classList.remove('active');
  document.querySelector('#register-form').hidden = false;
  document.querySelector('#login-form').hidden = true;
  document.querySelector('#auth-error').textContent = '';
});

document.querySelector('#login-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const errEl = document.querySelector('#auth-error');
  errEl.textContent = '';
  try {
    const data = await apiFetch('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        email: document.querySelector('#login-email').value.trim(),
        password: document.querySelector('#login-password').value,
      }),
    });
    state.token = data.token;
    state.user = data.user;
    localStorage.setItem(TOKEN_KEY, data.token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    updateAuthUI();
    showView('home');
  } catch (err) {
    errEl.textContent = err.message;
  }
});

document.querySelector('#register-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const errEl = document.querySelector('#auth-error');
  errEl.textContent = '';
  try {
    const data = await apiFetch('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        name: document.querySelector('#reg-name').value.trim(),
        email: document.querySelector('#reg-email').value.trim(),
        phone: document.querySelector('#reg-phone').value.trim(),
        farm_name: document.querySelector('#reg-farm').value.trim(),
        password: document.querySelector('#reg-password').value,
      }),
    });
    state.token = data.token;
    state.user = data.user;
    localStorage.setItem(TOKEN_KEY, data.token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    updateAuthUI();
    showView('home');
  } catch (err) {
    errEl.textContent = err.message;
  }
});

// ==========================================================
// HOME DASHBOARD & AI PHOTO SCREENING
// ==========================================================

async function loadDashboard() {
  updateSelectedCowHint();
  if (!state.token) {
    const localCows = getLocalStore('cowcare_cows');
    const localHist = getLocalStore('cowcare_history');
    document.querySelector('#kpi-calf-count').textContent = '0';
    document.querySelector('#kpi-cow-count').textContent = String(localCows.length);
    document.querySelector('#kpi-feeding-status').textContent = '—';
    document.querySelector('#kpi-reminder-count').textContent = '—';
    document.querySelector('#dashboard-calves-section').hidden = true;
    renderHomeRecentChecks(localHist.slice(0, 4).map(h => ({
      animal_name: h.cowName,
      condition: h.condition,
      status: h.status,
      confidence: h.confidence,
      created_at: h.date,
    })));
    return;
  }

  try {
    const dash = await apiFetch('/api/dashboard');
    document.querySelector('#kpi-calf-count').textContent = String(dash.calf_count);
    document.querySelector('#kpi-cow-count').textContent = String(dash.cow_count);
    const done = dash.today_feedings?.completed || 0;
    const planned = (dash.today_feedings?.planned || 0) + done;
    document.querySelector('#kpi-feeding-status').textContent = planned > 0 ? `${done}/${planned}` : '0';
    document.querySelector('#kpi-reminder-count').textContent =
      dash.overdue_reminders > 0
        ? `${dash.pending_reminders} (${dash.overdue_reminders} overdue)`
        : String(dash.pending_reminders);

    const calvesSec = document.querySelector('#dashboard-calves-section');
    const calvesList = document.querySelector('#dashboard-calves-list');
    if (dash.calves && dash.calves.length > 0) {
      calvesSec.hidden = false;
      calvesList.innerHTML = dash.calves.map(c => `
        <article class="mini-calf-card">
          <strong>${escapeHtml(c.name)}</strong>
          <p class="muted" style="font-size:13px;margin:4px 0;">DOB: ${escapeHtml(c.dob)}</p>
          <span class="badge">${escapeHtml(c.age.display)}</span>
        </article>
      `).join('');
    } else {
      calvesSec.hidden = true;
    }

    renderHomeRecentChecks(dash.recent_screenings || []);
  } catch (err) {
    console.warn('Dashboard load failed:', err.message);
  }
}

function renderHomeRecentChecks(items) {
  const container = document.querySelector('#home-recent-list');
  if (!items || items.length === 0) {
    container.innerHTML = `
      <div class="empty-checks">
        <span class="empty-icon">▤</span>
        <div>
          <strong>No recent checks yet</strong>
          <p>Your completed health checks will appear here.</p>
        </div>
      </div>`;
    return;
  }
  container.innerHTML = items.map(item => `
    <div class="schedule-item">
      <div>
        <strong>${escapeHtml(item.animal_name)}</strong>
        <p class="muted" style="font-size:13px;margin:2px 0 0;">${escapeHtml(item.condition)} · ${new Date(item.created_at).toLocaleDateString()}</p>
      </div>
      <span class="badge ${String(item.status || '').toLowerCase()}">${escapeHtml(item.status)}</span>
    </div>
  `).join('');
}

function updateSelectedCowHint() {
  const hint = document.querySelector('#selected-cow-hint');
  if (!hint) return;
  if (!state.selectedCowId) {
    hint.hidden = true;
    return;
  }
  const cow = state.cows.find(c => c.id === state.selectedCowId) || getLocalStore('cowcare_cows').find(c => c.id === state.selectedCowId);
  if (cow) {
    hint.textContent = `Selected cow for screening: ${cow.name}`;
    hint.hidden = false;
  } else {
    hint.hidden = true;
  }
}

const photoInput = document.querySelector('#photo');
const statusText = document.querySelector('#state');
const errorBox = document.querySelector('#result');

document.querySelector('#take-photo')?.addEventListener('click', () => {
  photoInput.setAttribute('capture', 'environment');
  photoInput.click();
});
document.querySelector('#choose-gallery')?.addEventListener('click', () => {
  photoInput.removeAttribute('capture');
  photoInput.click();
});
document.querySelector('#quick-milk-calc')?.addEventListener('click', () => showView('milk-calculator'));
document.querySelector('#back-to-home')?.addEventListener('click', () => showView('home'));

photoInput?.addEventListener('change', () => {
  const file = photoInput.files?.[0] || null;
  photoInput.value = '';
  if (!file) return;
  state.lastFile = file;
  errorBox.hidden = true;
  analyzePhoto(file);
});

async function analyzePhoto(file) {
  if (!file) return;
  statusText.textContent = 'Analyzing cow photo…';
  errorBox.hidden = true;
  const body = new FormData();
  body.append('file', file);
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30000);
  try {
    const response = await fetch(`${API_URL}/predict`, { method: 'POST', body, signal: controller.signal });
    const contentType = response.headers.get('content-type') || '';
    if (!contentType.includes('application/json')) {
      showErrorResult('BACKEND NOT CONNECTED', 'Backend API is not connected. Set COWCARE_AI_API_URL in Vercel to your FastAPI server URL.', false);
      return;
    }
    const data = await response.json();
    if (!response.ok || data.success === false) {
      showErrorResult('AI ANALYSIS UNAVAILABLE', data.message || 'The image could not be analyzed.', true);
    } else {
      renderAiResult(data);
    }
  } catch (err) {
    showErrorResult(err.name === 'AbortError' ? 'TIMED OUT' : 'CONNECTION ERROR', 'Could not reach AI screening server. Please try again.', true);
  } finally {
    clearTimeout(timeout);
    statusText.textContent = '';
  }
}

function showErrorResult(title, message, retry = false) {
  errorBox.className = 'card result';
  errorBox.innerHTML = `<p class="eyebrow">${escapeHtml(title)}</p><h3>${escapeHtml(message)}</h3>${retry ? '<button class="btn-primary" id="retry-ai" type="button">Retry</button>' : ''}`;
  errorBox.hidden = false;
  document.querySelector('#retry-ai')?.addEventListener('click', () => analyzePhoto(state.lastFile));
}

function renderAiResult(data) {
  state.lastPrediction = data;
  const conditionMap = {
    healthy: { label: 'Healthy', status: 'GREEN' },
    lumpy: { label: 'Possible Lumpy Skin Disease', status: 'RED' },
    'foot-and-mouth': { label: 'Possible Foot-and-Mouth Disease', status: 'RED' },
  };
  const raw = String(data.condition || '').toLowerCase();
  const mapped = conditionMap[raw];
  const label = mapped?.label || raw.replaceAll('-', ' ') || 'Unknown';
  const statusCode = String(data.status || mapped?.status || 'YELLOW').toUpperCase();

  const page = document.querySelector('#result-page');
  page.className = `result-page status-${statusCode.toLowerCase()}`;
  document.querySelector('#result-status').textContent = statusCode;
  document.querySelector('#result-condition').textContent = label;
  document.querySelector('#result-condition-detail').textContent = label;
  document.querySelector('#result-message').textContent = data.message || 'Screening completed.';
  const conf = Number(data.confidence);
  document.querySelector('#result-confidence').textContent = Number.isFinite(conf) ? `${conf.toFixed(1)}%` : '—';

  const saveNameInput = document.querySelector('#save-cow-name');
  if (state.selectedCowId) {
    const matched = state.cows.find(c => c.id === state.selectedCowId) || getLocalStore('cowcare_cows').find(c => c.id === state.selectedCowId);
    if (matched) saveNameInput.value = matched.name;
  }
  document.querySelector('#save-box').hidden = true;
  document.querySelector('#save-confirmation').textContent = '';
  showView('result');
}

document.querySelector('#save-result')?.addEventListener('click', () => {
  document.querySelector('#save-box').hidden = false;
  document.querySelector('#save-cow-name').focus();
});
document.querySelector('#cancel-save')?.addEventListener('click', () => {
  document.querySelector('#save-box').hidden = true;
});

document.querySelector('#confirm-save')?.addEventListener('click', async () => {
  const cowName = document.querySelector('#save-cow-name').value.trim();
  if (!cowName || !state.lastPrediction) return;
  const confEl = document.querySelector('#save-confirmation');

  if (state.token) {
    try {
      await apiFetch('/api/screenings', {
        method: 'POST',
        body: JSON.stringify({
          cow_id: state.selectedCowId || '',
          animal_name: cowName,
          condition: state.lastPrediction.condition || 'unknown',
          confidence: state.lastPrediction.confidence ?? null,
          status: state.lastPrediction.status || 'YELLOW',
          message: state.lastPrediction.message || '',
        }),
      });
      confEl.textContent = 'Saved to your farm database!';
      document.querySelector('#save-box').hidden = true;
    } catch (err) {
      confEl.textContent = err.message;
    }
  } else {
    const history = getLocalStore('cowcare_history');
    const cows = getLocalStore('cowcare_cows');
    let cow = cows.find(c => c.name.toLowerCase() === cowName.toLowerCase());
    if (!cow) {
      cow = { id: String(Date.now()), name: cowName, breed: '', age: '', notes: '', createdAt: new Date().toISOString() };
      cows.push(cow);
    }
    const rec = {
      id: String(Date.now()),
      cowId: cow.id,
      cowName: cow.name,
      date: new Date().toISOString(),
      condition: state.lastPrediction.condition,
      confidence: state.lastPrediction.confidence,
      status: state.lastPrediction.status,
      message: state.lastPrediction.message,
    };
    history.unshift(rec);
    cow.latestStatus = rec.status;
    cow.latestCondition = rec.condition;
    cow.lastChecked = rec.date;
    setLocalStore('cowcare_history', history);
    setLocalStore('cowcare_cows', cows);
    confEl.textContent = 'Saved locally on this device (sign in to sync to database).';
    document.querySelector('#save-box').hidden = true;
  }
});

// ==========================================================
// CALVES & WEIGHT GROWTH MONITORING
// ==========================================================

function requireAuthOrPrompt(msgEl) {
  if (state.token) return true;
  if (msgEl) msgEl.textContent = 'Please sign in first to manage farm records in the database.';
  return false;
}

async function loadCalves() {
  const listEl = document.querySelector('#calf-list');
  const msgEl = document.querySelector('#calf-status-msg');
  msgEl.textContent = '';
  if (!state.token) {
    listEl.innerHTML = `<article class="card surface-card"><h3>Sign in to manage calves</h3><p class="muted">Register calves, track automatic age, and monitor growth charts.</p><div class="form-actions"><button class="btn-primary" id="calves-signin-cta" type="button">Sign In / Register</button></div></article>`;
    document.querySelector('#calves-signin-cta')?.addEventListener('click', () => showView('auth'));
    return;
  }
  try {
    state.calves = await apiFetch('/api/calves');
    renderCalves();
  } catch (err) {
    msgEl.textContent = err.message;
  }
}

function renderCalves() {
  const listEl = document.querySelector('#calf-list');
  if (!state.calves.length) {
    listEl.innerHTML = `<article class="card surface-card"><h3>No calves registered yet</h3><p class="muted">Click "Register Calf" above to add your first calf.</p></article>`;
    return;
  }
  listEl.innerHTML = state.calves.map(c => `
    <article class="card surface-card calf-card">
      <div class="card-top">
        <div>
          <h3 style="margin:0;">${escapeHtml(c.name)} ${c.tag_id ? `<small class="muted">(${escapeHtml(c.tag_id)})</small>` : ''}</h3>
          <p class="muted" style="margin:2px 0 0;font-size:13px;">${escapeHtml(c.gender)} · ${escapeHtml(c.breed || 'Breed not set')}</p>
        </div>
        <span class="badge">${escapeHtml(c.age.display)}</span>
      </div>
      <div class="card-meta">
        <span><strong>DOB:</strong> ${escapeHtml(c.dob)}</span>
        <span><strong>Current Wt:</strong> ${c.current_weight_kg} kg</span>
        <span><strong>Birth Wt:</strong> ${c.birth_weight_kg} kg</span>
        <span><strong>Mother:</strong> ${escapeHtml(c.mother_name || '—')}</span>
        <span><strong>Rec. Milk:</strong> ${c.milk_recommendation.daily_milk_liters} L/day</span>
        <span><strong>Sessions:</strong> ${c.milk_recommendation.sessions_per_day}/day</span>
      </div>
      <div class="card-actions">
        <button class="btn-primary" data-view-calf="${c.id}" type="button">Growth &amp; Weight</button>
        <button class="secondary-button" data-calc-calf="${c.id}" type="button">Milk Calc</button>
        <button class="secondary-button" data-edit-calf="${c.id}" type="button">Edit</button>
        <button class="delete-button" data-delete-calf="${c.id}" type="button">Delete</button>
      </div>
    </article>
  `).join('');

  listEl.querySelectorAll('[data-view-calf]').forEach(btn =>
    btn.addEventListener('click', () => openCalfDetail(btn.dataset.viewCalf))
  );
  listEl.querySelectorAll('[data-calc-calf]').forEach(btn =>
    btn.addEventListener('click', () => {
      showView('milk-calculator').then(() => {
        const sel = document.querySelector('#calc-calf-select');
        sel.value = btn.dataset.calcCalf;
        sel.dispatchEvent(new Event('change'));
      });
    })
  );
  listEl.querySelectorAll('[data-edit-calf]').forEach(btn =>
    btn.addEventListener('click', () => startEditCalf(btn.dataset.editCalf))
  );
  listEl.querySelectorAll('[data-delete-calf]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('calf', btn.dataset.deleteCalf))
  );
}

document.querySelector('#show-calf-form')?.addEventListener('click', () => {
  if (!requireAuthOrPrompt(document.querySelector('#calf-status-msg'))) return showView('auth');
  document.querySelector('#calf-form-title').textContent = 'Register New Calf';
  document.querySelector('#calf-edit-id').value = '';
  document.querySelector('#calf-form').reset();
  document.querySelector('#calf-dob').max = todayIso();
  document.querySelector('#calf-form').hidden = false;
});

document.querySelector('#cancel-calf-form')?.addEventListener('click', () => {
  document.querySelector('#calf-form').reset();
  document.querySelector('#calf-form').hidden = true;
});

function startEditCalf(calfId) {
  const c = state.calves.find(x => x.id === calfId);
  if (!c) return;
  document.querySelector('#calf-form-title').textContent = `Edit Calf: ${c.name}`;
  document.querySelector('#calf-edit-id').value = c.id;
  document.querySelector('#calf-name').value = c.name;
  document.querySelector('#calf-tag').value = c.tag_id || '';
  document.querySelector('#calf-dob').value = c.dob;
  document.querySelector('#calf-dob').max = todayIso();
  document.querySelector('#calf-gender').value = c.gender;
  document.querySelector('#calf-breed').value = c.breed || '';
  document.querySelector('#calf-birth-weight').value = c.birth_weight_kg;
  document.querySelector('#calf-mother').value = c.mother_name || '';
  document.querySelector('#calf-notes').value = c.notes || '';
  document.querySelector('#calf-form').hidden = false;
  document.querySelector('#calf-form').scrollIntoView({ behavior: 'smooth' });
}

document.querySelector('#calf-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const msgEl = document.querySelector('#calf-status-msg');
  const editId = document.querySelector('#calf-edit-id').value;
  const payload = {
    name: document.querySelector('#calf-name').value.trim(),
    tag_id: document.querySelector('#calf-tag').value.trim(),
    dob: document.querySelector('#calf-dob').value,
    gender: document.querySelector('#calf-gender').value,
    breed: document.querySelector('#calf-breed').value.trim(),
    birth_weight_kg: Number(document.querySelector('#calf-birth-weight').value),
    mother_name: document.querySelector('#calf-mother').value.trim(),
    notes: document.querySelector('#calf-notes').value.trim(),
    create_default_reminders: !editId,
  };
  try {
    if (editId) {
      await apiFetch(`/api/calves/${editId}`, { method: 'PUT', body: JSON.stringify(payload) });
      msgEl.textContent = 'Calf profile updated.';
    } else {
      await apiFetch('/api/calves', { method: 'POST', body: JSON.stringify(payload) });
      msgEl.textContent = 'Calf registered and starter milestone reminders created!';
    }
    e.target.reset();
    e.target.hidden = true;
    await loadCalves();
  } catch (err) {
    msgEl.textContent = err.message;
  }
});

async function openCalfDetail(calfId) {
  state.activeCalfDetailId = calfId;
  const calf = state.calves.find(c => c.id === calfId);
  if (!calf) return;
  const panel = document.querySelector('#calf-detail-panel');
  panel.hidden = false;
  document.querySelector('#detail-calf-name').textContent = `${calf.name} — Growth & Weight History`;
  document.querySelector('#detail-calf-meta').textContent = `DOB: ${calf.dob} · Age: ${calf.age.display} · Mother: ${calf.mother_name || '—'}`;
  document.querySelector('#weight-calf-id').value = calf.id;
  document.querySelector('#weight-date').value = todayIso();
  document.querySelector('#weight-date').min = calf.dob;
  document.querySelector('#weight-date').max = todayIso();

  try {
    const growth = await apiFetch(`/api/calves/${calfId}/weights`);
    renderGrowthPanel(calf, growth);
    panel.scrollIntoView({ behavior: 'smooth' });
  } catch (err) {
    document.querySelector('#calf-status-msg').textContent = err.message;
  }
}

document.querySelector('#close-calf-detail')?.addEventListener('click', () => {
  document.querySelector('#calf-detail-panel').hidden = true;
  state.activeCalfDetailId = null;
});

function renderGrowthPanel(calf, growth) {
  document.querySelector('#growth-kpis').innerHTML = `
    <div class="kpi-card"><span class="kpi-label">Birth Weight</span><strong class="kpi-value">${growth.birth_weight_kg} kg</strong></div>
    <div class="kpi-card"><span class="kpi-label">Latest Recorded</span><strong class="kpi-value">${growth.latest_weight_kg != null ? `${growth.latest_weight_kg} kg` : 'No entries'}</strong></div>
    <div class="kpi-card"><span class="kpi-label">Total Gain</span><strong class="kpi-value">${growth.total_gain_kg != null ? `+${growth.total_gain_kg} kg` : '—'}</strong></div>
    <div class="kpi-card"><span class="kpi-label">Avg Daily Gain</span><strong class="kpi-value">${growth.overall_adg_kg_per_day != null ? `${growth.overall_adg_kg_per_day} kg/d` : '—'}</strong></div>
    <div class="kpi-card"><span class="kpi-label">Age Ref Target</span><strong class="kpi-value">${growth.current_reference_weight_kg} kg</strong></div>
  `;

  const tbody = document.querySelector('#weight-table-body');
  if (!growth.records.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted">No weight measurements recorded yet. Add a real measurement above.</td></tr>`;
  } else {
    tbody.innerHTML = growth.records.map(r => `
      <tr>
        <td>${escapeHtml(r.recorded_date)}</td>
        <td>${r.age_days} days</td>
        <td><strong>${r.weight_kg} kg</strong></td>
        <td>+${r.gain_since_birth_kg} kg</td>
        <td>${r.adg_kg_per_day != null ? `${r.adg_kg_per_day} kg/d` : '—'}</td>
        <td>${r.reference_weight_kg} kg</td>
        <td><button class="delete-button" data-delete-weight="${r.id}" type="button">Delete</button></td>
      </tr>
    `).join('');
    tbody.querySelectorAll('[data-delete-weight]').forEach(btn =>
      btn.addEventListener('click', () => openDeleteDialog('weight', btn.dataset.deleteWeight))
    );
  }

  renderGrowthChart(calf, growth);
}

function renderGrowthChart(calf, growth) {
  const box = document.querySelector('#growth-chart-container');
  const points = [
    { age: 0, actual: growth.birth_weight_kg, ref: growth.birth_weight_kg, label: 'Birth' },
    ...growth.records.map(r => ({
      age: r.age_days,
      actual: r.weight_kg,
      ref: r.reference_weight_kg,
      label: r.recorded_date,
    })),
  ];

  const maxAge = Math.max(30, calf.age.age_days, ...points.map(p => p.age));
  const maxW = Math.max(60, growth.current_reference_weight_kg + 10, ...points.map(p => Math.max(p.actual, p.ref) + 10));
  const minW = Math.max(0, Math.min(...points.map(p => p.actual)) - 5);

  const W = 680;
  const H = 220;
  const padL = 46;
  const padR = 20;
  const padT = 18;
  const padB = 34;

  const xPos = age => padL + ((age / maxAge) * (W - padL - padR));
  const yPos = wt => H - padB - (((wt - minW) / (maxW - minW || 1)) * (H - padT - padB));

  const refPath = [
    { age: 0, wt: growth.birth_weight_kg },
    { age: maxAge, wt: growth.birth_weight_kg + Math.min(maxAge, 30) * 0.55 + Math.max(0, Math.min(maxAge - 30, 60)) * 0.70 + Math.max(0, maxAge - 90) * 0.75 },
  ]
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${xPos(p.age).toFixed(1)} ${yPos(p.wt).toFixed(1)}`)
    .join(' ');

  const actualPath = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${xPos(p.age).toFixed(1)} ${yPos(p.actual).toFixed(1)}`)
    .join(' ');

  box.innerHTML = `
    <svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Calf weight growth chart">
      <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="currentColor" stroke-opacity="0.25"/>
      <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="currentColor" stroke-opacity="0.25"/>
      <text x="6" y="${padT + 8}" font-size="11" fill="currentColor" opacity="0.7">${Math.round(maxW)}kg</text>
      <text x="6" y="${H - padB}" font-size="11" fill="currentColor" opacity="0.7">${Math.round(minW)}kg</text>
      <text x="${padL}" y="${H - 10}" font-size="11" fill="currentColor" opacity="0.7">0d</text>
      <text x="${W - padR - 34}" y="${H - 10}" font-size="11" fill="currentColor" opacity="0.7">${maxAge}d</text>
      <path d="${refPath}" fill="none" stroke="#b37400" stroke-width="2" stroke-dasharray="6 4"/>
      <path d="${actualPath}" fill="none" stroke="#1f6b43" stroke-width="3"/>
      ${points.map(p => `<circle cx="${xPos(p.age).toFixed(1)}" cy="${yPos(p.actual).toFixed(1)}" r="4.5" fill="#1f6b43"><title>${escapeHtml(p.label)}: ${p.actual} kg (Ref: ${p.ref} kg)</title></circle>`).join('')}
    </svg>
    <div style="display:flex;gap:16px;font-size:12px;margin-top:6px;flex-wrap:wrap;">
      <span><strong style="color:#1f6b43;">━━</strong> Recorded Weight</span>
      <span><strong style="color:#b37400;">- - -</strong> Age-Specific Dairy Reference</span>
    </div>
  `;
}

document.querySelector('#weight-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const calfId = document.querySelector('#weight-calf-id').value;
  try {
    const growth = await apiFetch(`/api/calves/${calfId}/weights`, {
      method: 'POST',
      body: JSON.stringify({
        recorded_date: document.querySelector('#weight-date').value,
        weight_kg: Number(document.querySelector('#weight-kg').value),
        notes: document.querySelector('#weight-notes').value.trim(),
      }),
    });
    document.querySelector('#weight-kg').value = '';
    document.querySelector('#weight-notes').value = '';
    await loadCalves();
    const calf = state.calves.find(c => c.id === calfId);
    if (calf) renderGrowthPanel(calf, growth);
  } catch (err) {
    document.querySelector('#calf-status-msg').textContent = err.message;
  }
});

// ==========================================================
// SMART MILK REQUIREMENT CALCULATOR
// ==========================================================

async function prepareMilkCalculator() {
  const select = document.querySelector('#calc-calf-select');
  if (state.token) {
    try {
      state.calves = await apiFetch('/api/calves');
    } catch {
      // ignore if fails
    }
  }
  select.innerHTML = `<option value="">-- Enter manually --</option>` + state.calves.map(c =>
    `<option value="${c.id}">${escapeHtml(c.name)} (${c.current_weight_kg} kg, ${c.age.age_days} days)</option>`
  ).join('');
}

document.querySelector('#calc-calf-select')?.addEventListener('change', e => {
  const calf = state.calves.find(c => c.id === e.target.value);
  if (!calf) return;
  document.querySelector('#calc-weight').value = calf.current_weight_kg;
  document.querySelector('#calc-age-days').value = calf.age.age_days;
  if (calf.age.age_days <= 4) document.querySelector('#calc-feed-type').value = 'colostrum_transition';
  else document.querySelector('#calc-feed-type').value = 'whole_milk';
});

document.querySelector('#milk-calc-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const errEl = document.querySelector('#calc-error');
  errEl.textContent = '';
  const weight_kg = Number(document.querySelector('#calc-weight').value);
  const age_days = Number(document.querySelector('#calc-age-days').value);
  const feeding_type = document.querySelector('#calc-feed-type').value;

  try {
    const res = await apiFetch('/api/milk-calculator', {
      method: 'POST',
      body: JSON.stringify({ weight_kg, age_days, feeding_type }),
    });
    state.lastMilkResult = res;
    document.querySelector('#milk-stage-label').textContent = res.stage_label;
    document.querySelector('#res-daily-liters').textContent = `${res.daily_milk_liters} L`;
    document.querySelector('#res-sessions').textContent = `${res.sessions_per_day}`;
    document.querySelector('#res-per-session').textContent = `${res.liters_per_session} L`;
    document.querySelector('#milk-result-kpis').hidden = false;

    const schedBox = document.querySelector('#milk-schedule-box');
    const schedList = document.querySelector('#milk-schedule-list');
    if (res.schedule && res.schedule.length) {
      schedBox.hidden = false;
      schedList.innerHTML = res.schedule.map(s => `
        <div class="schedule-item">
          <div><strong>${escapeHtml(s.session)}</strong><br><small class="muted">${escapeHtml(s.time_window)}</small></div>
          <span class="badge">${s.liters} L</span>
        </div>
      `).join('');
    } else {
      schedBox.hidden = true;
    }

    document.querySelector('#milk-instructions-box').hidden = false;
    document.querySelector('#milk-instructions-list').innerHTML = res.instructions.map(i => `<li>${escapeHtml(i)}</li>`).join('');
    document.querySelector('#milk-disclaimer-text').textContent = res.disclaimer;

    const selectedCalfId = document.querySelector('#calc-calf-select').value;
    document.querySelector('#milk-save-plan-row').hidden = !(state.token && selectedCalfId && res.schedule.length > 0);
    document.querySelector('#milk-save-status').textContent = '';
  } catch (err) {
    errEl.textContent = err.message;
  }
});

document.querySelector('#save-milk-plan-btn')?.addEventListener('click', async () => {
  const calfId = document.querySelector('#calc-calf-select').value;
  if (!calfId || !state.lastMilkResult || !state.token) return;
  const statusEl = document.querySelector('#milk-save-status');
  const today = todayIso();
  try {
    for (const slot of state.lastMilkResult.schedule) {
      await apiFetch('/api/feedings', {
        method: 'POST',
        body: JSON.stringify({
          calf_id: calfId,
          feeding_date: today,
          session: slot.session,
          planned_liters: slot.liters,
          actual_liters: null,
          feed_type: state.lastMilkResult.feeding_type,
          status: 'Planned',
          notes: `Generated from Milk Calculator (${state.lastMilkResult.stage_label})`,
        }),
      });
    }
    statusEl.textContent = "Saved to Today's Feeding Plan!";
  } catch (err) {
    statusEl.textContent = err.message;
  }
});

// ==========================================================
// FEEDING MANAGEMENT
// ==========================================================

async function loadFeedings() {
  const tbody = document.querySelector('#feeding-table-body');
  const msgEl = document.querySelector('#feeding-status-msg');
  msgEl.textContent = '';
  if (!state.token) {
    tbody.innerHTML = `<tr><td colspan="7">Please sign in to manage daily feeding records.</td></tr>`;
    return;
  }
  try {
    if (!state.calves.length) state.calves = await apiFetch('/api/calves');
    populateCalfSelects(['#feed-filter-calf', '#feed-calf'], true);
    const dateVal = document.querySelector('#feed-filter-date').value;
    const calfVal = document.querySelector('#feed-filter-calf').value;
    const params = new URLSearchParams();
    if (dateVal) params.set('feeding_date', dateVal);
    if (calfVal) params.set('calf_id', calfVal);
    const q = params.toString() ? `?${params.toString()}` : '';
    state.feedings = await apiFetch(`/api/feedings${q}`);
    renderFeedings();
  } catch (err) {
    msgEl.textContent = err.message;
  }
}

function populateCalfSelects(selectors, includeAllOnFirst = false) {
  selectors.forEach((sel, idx) => {
    const el = document.querySelector(sel);
    if (!el) return;
    const current = el.value;
    const prefix = idx === 0 && includeAllOnFirst ? '<option value="">All Calves</option>' : '';
    el.innerHTML = prefix + state.calves.map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join('');
    if (current) el.value = current;
  });
}

function renderFeedings() {
  const plannedTotal = state.feedings.reduce((acc, f) => acc + Number(f.planned_liters || 0), 0);
  const actualTotal = state.feedings.reduce((acc, f) => acc + Number(f.actual_liters || 0), 0);
  const completedCount = state.feedings.filter(f => f.status === 'Completed').length;

  document.querySelector('#feeding-summary-kpis').innerHTML = `
    <div class="kpi-card"><span class="kpi-label">Total Sessions</span><strong class="kpi-value">${state.feedings.length}</strong></div>
    <div class="kpi-card"><span class="kpi-label">Completed</span><strong class="kpi-value">${completedCount}</strong></div>
    <div class="kpi-card"><span class="kpi-label">Planned Milk</span><strong class="kpi-value">${plannedTotal.toFixed(1)} L</strong></div>
    <div class="kpi-card"><span class="kpi-label">Actual Fed</span><strong class="kpi-value">${actualTotal.toFixed(1)} L</strong></div>
  `;

  const tbody = document.querySelector('#feeding-table-body');
  if (!state.feedings.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted">No feeding sessions recorded for the selected filter.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.feedings.map(f => `
    <tr>
      <td>${escapeHtml(f.feeding_date)}</td>
      <td><strong>${escapeHtml(f.calf_name)}</strong></td>
      <td>${escapeHtml(f.session)}</td>
      <td>${f.planned_liters} L</td>
      <td>${f.actual_liters != null ? `${f.actual_liters} L` : '—'}</td>
      <td><span class="badge ${f.status === 'Completed' ? 'green' : f.status === 'Skipped' ? 'red' : 'yellow'}">${escapeHtml(f.status)}</span></td>
      <td>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          ${f.status !== 'Completed' ? `<button class="btn-primary" style="padding:6px 10px;min-height:34px;font-size:12px;" data-complete-feed="${f.id}" data-planned="${f.planned_liters}" type="button">Mark Fed</button>` : ''}
          <button class="delete-button" style="padding:6px 10px;min-height:34px;font-size:12px;" data-delete-feed="${f.id}" type="button">Delete</button>
        </div>
      </td>
    </tr>
  `).join('');

  tbody.querySelectorAll('[data-complete-feed]').forEach(btn =>
    btn.addEventListener('click', async () => {
      try {
        await apiFetch(`/api/feedings/${btn.dataset.completeFeed}`, {
          method: 'PUT',
          body: JSON.stringify({ status: 'Completed', actual_liters: Number(btn.dataset.planned) }),
        });
        await loadFeedings();
      } catch (err) {
        document.querySelector('#feeding-status-msg').textContent = err.message;
      }
    })
  );
  tbody.querySelectorAll('[data-delete-feed]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('feeding', btn.dataset.deleteFeed))
  );
}

document.querySelector('#feed-filter-date')?.addEventListener('change', loadFeedings);
document.querySelector('#feed-filter-calf')?.addEventListener('change', loadFeedings);
document.querySelector('#feed-filter-clear')?.addEventListener('click', () => {
  document.querySelector('#feed-filter-date').value = '';
  document.querySelector('#feed-filter-calf').value = '';
  loadFeedings();
});

document.querySelector('#show-feeding-form')?.addEventListener('click', () => {
  if (!requireAuthOrPrompt(document.querySelector('#feeding-status-msg'))) return showView('auth');
  if (!state.calves.length) {
    document.querySelector('#feeding-status-msg').textContent = 'Please register a calf first before logging feedings.';
    return;
  }
  document.querySelector('#feed-date').value = todayIso();
  document.querySelector('#feeding-form').hidden = false;
});

document.querySelector('#cancel-feeding-form')?.addEventListener('click', () => {
  document.querySelector('#feeding-form').hidden = true;
});

document.querySelector('#feeding-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const actualRaw = document.querySelector('#feed-actual').value;
  try {
    await apiFetch('/api/feedings', {
      method: 'POST',
      body: JSON.stringify({
        calf_id: document.querySelector('#feed-calf').value,
        feeding_date: document.querySelector('#feed-date').value,
        session: document.querySelector('#feed-session').value,
        planned_liters: Number(document.querySelector('#feed-planned').value),
        actual_liters: actualRaw === '' ? null : Number(actualRaw),
        status: document.querySelector('#feed-status').value,
        notes: document.querySelector('#feed-notes').value.trim(),
      }),
    });
    e.target.reset();
    e.target.hidden = true;
    document.querySelector('#feeding-status-msg').textContent = 'Feeding record saved.';
    await loadFeedings();
  } catch (err) {
    document.querySelector('#feeding-status-msg').textContent = err.message;
  }
});

// ==========================================================
// AUTOMATIC REMINDERS
// ==========================================================

async function loadReminders() {
  const listEl = document.querySelector('#reminder-list');
  const msgEl = document.querySelector('#reminder-status-msg');
  msgEl.textContent = '';
  if (!state.token) {
    listEl.innerHTML = `<article class="card surface-card"><h3>Sign in to view reminders</h3><p class="muted">Track feeding, weight updates, vaccinations, deworming, and checkups.</p></article>`;
    return;
  }
  try {
    if (!state.calves.length) state.calves = await apiFetch('/api/calves');
    const remCalf = document.querySelector('#rem-calf');
    remCalf.innerHTML = `<option value="">General Herd</option>` + state.calves.map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join('');
    state.reminders = await apiFetch('/api/reminders');
    renderReminders();
  } catch (err) {
    msgEl.textContent = err.message;
  }
}

function renderReminders() {
  const statusFilter = document.querySelector('#rem-filter-status').value;
  const catFilter = document.querySelector('#rem-filter-category').value;
  const filtered = state.reminders.filter(r => {
    if (statusFilter === 'pending' && r.is_completed === 1) return false;
    if (statusFilter === 'completed' && r.is_completed === 0) return false;
    if (catFilter && r.category !== catFilter) return false;
    return true;
  });

  const listEl = document.querySelector('#reminder-list');
  if (!filtered.length) {
    listEl.innerHTML = `<article class="card surface-card"><h3>No reminders match this filter</h3><p class="muted">Create a reminder or register a calf to generate milestone reminders.</p></article>`;
    return;
  }
  const today = todayIso();
  listEl.innerHTML = filtered.map(r => {
    const overdue = r.is_completed === 0 && r.due_date < today;
    return `
      <article class="card surface-card reminder-card ${r.is_completed === 1 ? 'completed' : ''}">
        <div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:4px;">
            <span class="badge">${escapeHtml(r.category)}</span>
            ${overdue ? '<span class="badge red">Overdue</span>' : ''}
            ${r.calf_name ? `<span class="muted" style="font-size:13px;">Calf: ${escapeHtml(r.calf_name)}</span>` : ''}
          </div>
          <h3 style="margin:4px 0;">${escapeHtml(r.title)}</h3>
          <p class="muted" style="margin:0;font-size:13px;">Due: ${escapeHtml(r.due_date)} ${r.due_time ? `at ${escapeHtml(r.due_time)}` : ''} ${r.notes ? `· ${escapeHtml(r.notes)}` : ''}</p>
        </div>
        <div class="card-actions">
          <button class="${r.is_completed === 1 ? 'secondary-button' : 'btn-primary'}" data-toggle-rem="${r.id}" type="button">
            ${r.is_completed === 1 ? 'Reopen' : '✓ Mark Done'}
          </button>
          <button class="delete-button" data-delete-rem="${r.id}" type="button">Delete</button>
        </div>
      </article>
    `;
  }).join('');

  listEl.querySelectorAll('[data-toggle-rem]').forEach(btn =>
    btn.addEventListener('click', async () => {
      try {
        await apiFetch(`/api/reminders/${btn.dataset.toggleRem}/toggle`, { method: 'PATCH' });
        await loadReminders();
      } catch (err) {
        document.querySelector('#reminder-status-msg').textContent = err.message;
      }
    })
  );
  listEl.querySelectorAll('[data-delete-rem]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('reminder', btn.dataset.deleteRem))
  );
}

document.querySelector('#rem-filter-status')?.addEventListener('change', renderReminders);
document.querySelector('#rem-filter-category')?.addEventListener('change', renderReminders);
document.querySelector('#show-reminder-form')?.addEventListener('click', () => {
  if (!requireAuthOrPrompt(document.querySelector('#reminder-status-msg'))) return showView('auth');
  document.querySelector('#rem-due-date').value = todayIso();
  document.querySelector('#reminder-form').hidden = false;
});
document.querySelector('#cancel-reminder-form')?.addEventListener('click', () => {
  document.querySelector('#reminder-form').hidden = true;
});
document.querySelector('#reminder-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  try {
    await apiFetch('/api/reminders', {
      method: 'POST',
      body: JSON.stringify({
        calf_id: document.querySelector('#rem-calf').value,
        category: document.querySelector('#rem-category').value,
        title: document.querySelector('#rem-title').value.trim(),
        due_date: document.querySelector('#rem-due-date').value,
        due_time: document.querySelector('#rem-due-time').value,
        notes: document.querySelector('#rem-notes').value.trim(),
      }),
    });
    e.target.reset();
    e.target.hidden = true;
    document.querySelector('#reminder-status-msg').textContent = 'Reminder created.';
    await loadReminders();
  } catch (err) {
    document.querySelector('#reminder-status-msg').textContent = err.message;
  }
});

// ==========================================================
// HEALTH RECORDS
// ==========================================================

async function loadHealthRecords() {
  const listEl = document.querySelector('#health-records-list');
  const msgEl = document.querySelector('#health-status-msg');
  msgEl.textContent = '';
  if (!state.token) {
    listEl.innerHTML = `<article class="card surface-card"><h3>Sign in to view health records</h3><p class="muted">Track symptoms, vaccinations, medications, and vet visits for each calf.</p></article>`;
    return;
  }
  try {
    if (!state.calves.length) state.calves = await apiFetch('/api/calves');
    populateCalfSelects(['#hr-calf'], false);
    const data = await apiFetch('/api/health-records');
    state.healthRecords = data.records || [];
    renderHealthRecords();
  } catch (err) {
    msgEl.textContent = err.message;
  }
}

function renderHealthRecords() {
  const listEl = document.querySelector('#health-records-list');
  if (!state.healthRecords.length) {
    listEl.innerHTML = `<article class="card surface-card"><h3>No health records yet</h3><p class="muted">Click "Add Health Record" to log vaccinations, symptoms, or vet visits.</p></article>`;
    return;
  }
  listEl.innerHTML = state.healthRecords.map(r => `
    <article class="card surface-card history-card">
      <div>
        <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px;">
          <span class="badge">${escapeHtml(r.record_type)}</span>
          <strong>${escapeHtml(r.calf_name)}</strong>
          <span class="muted" style="font-size:13px;">${escapeHtml(r.record_date)}</span>
        </div>
        <h3 style="margin:4px 0;">${escapeHtml(r.title)}</h3>
        ${r.symptoms ? `<p class="muted" style="margin:2px 0;"><strong>Symptoms:</strong> ${escapeHtml(r.symptoms)}</p>` : ''}
        ${r.medication ? `<p class="muted" style="margin:2px 0;"><strong>Medication:</strong> ${escapeHtml(r.medication)} ${r.dosage ? `(${escapeHtml(r.dosage)})` : ''}</p>` : ''}
        ${r.vet_name ? `<p class="muted" style="margin:2px 0;"><strong>Vet:</strong> ${escapeHtml(r.vet_name)}</p>` : ''}
        ${r.notes ? `<p class="muted" style="margin:2px 0;">${escapeHtml(r.notes)}</p>` : ''}
      </div>
      <button class="delete-button" data-delete-hr="${r.id}" type="button">Delete</button>
    </article>
  `).join('');

  listEl.querySelectorAll('[data-delete-hr]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('health', btn.dataset.deleteHr))
  );
}

document.querySelector('#show-health-form')?.addEventListener('click', () => {
  if (!requireAuthOrPrompt(document.querySelector('#health-status-msg'))) return showView('auth');
  if (!state.calves.length) {
    document.querySelector('#health-status-msg').textContent = 'Please register a calf first before adding health records.';
    return;
  }
  document.querySelector('#hr-date').value = todayIso();
  document.querySelector('#health-form').hidden = false;
});
document.querySelector('#cancel-health-form')?.addEventListener('click', () => {
  document.querySelector('#health-form').hidden = true;
});
document.querySelector('#health-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  try {
    await apiFetch('/api/health-records', {
      method: 'POST',
      body: JSON.stringify({
        calf_id: document.querySelector('#hr-calf').value,
        record_date: document.querySelector('#hr-date').value,
        record_type: document.querySelector('#hr-type').value,
        title: document.querySelector('#hr-title').value.trim(),
        symptoms: document.querySelector('#hr-symptoms').value.trim(),
        medication: document.querySelector('#hr-medication').value.trim(),
        dosage: document.querySelector('#hr-dosage').value.trim(),
        vet_name: document.querySelector('#hr-vet').value.trim(),
        notes: document.querySelector('#hr-notes').value.trim(),
      }),
    });
    e.target.reset();
    e.target.hidden = true;
    document.querySelector('#health-status-msg').textContent = 'Health record saved.';
    await loadHealthRecords();
  } catch (err) {
    document.querySelector('#health-status-msg').textContent = err.message;
  }
});

// ==========================================================
// MY COWS & SCREENING HISTORY
// ==========================================================

async function loadCows() {
  const msgEl = document.querySelector('#cow-delete-status');
  msgEl.textContent = '';
  if (state.token) {
    try {
      state.cows = await apiFetch('/api/cows');
    } catch (err) {
      msgEl.textContent = err.message;
    }
  } else {
    state.cows = getLocalStore('cowcare_cows');
  }
  renderCows();
}

function renderCows() {
  const list = document.querySelector('#cow-list');
  if (!state.cows.length) {
    list.innerHTML = `<article class="card surface-card"><h3>No cows saved yet</h3><p class="muted">Add a cow to link AI skin screenings to her profile.</p></article>`;
    return;
  }
  list.innerHTML = state.cows.map(cow => {
    const status = cow.latest_status || cow.latestStatus || '';
    const cond = cow.latest_condition || cow.latestCondition || '';
    return `
      <article class="card surface-card cow-card">
        <div>
          <h3 style="margin:0 0 4px;">${escapeHtml(cow.name)}</h3>
          <p class="muted" style="margin:0;">${escapeHtml([cow.breed, cow.age].filter(Boolean).join(' · ') || 'No breed/age added')}</p>
          ${status ? `<p class="muted" style="margin:4px 0 0;font-size:13px;">Latest: <span class="badge ${status.toLowerCase()}">${escapeHtml(status)}</span> ${escapeHtml(cond)}</p>` : ''}
        </div>
        <div class="card-actions">
          <button class="btn-primary" data-check-cow="${cow.id}" type="button">Check Health</button>
          <button class="secondary-button" data-edit-cow="${cow.id}" type="button">Edit</button>
          <button class="delete-button" data-delete-cow="${cow.id}" type="button">Delete</button>
        </div>
      </article>
    `;
  }).join('');

  list.querySelectorAll('[data-check-cow]').forEach(btn =>
    btn.addEventListener('click', () => {
      state.selectedCowId = btn.dataset.checkCow;
      localStorage.setItem(SELECTED_COW_KEY, state.selectedCowId);
      showView('home');
    })
  );
  list.querySelectorAll('[data-edit-cow]').forEach(btn =>
    btn.addEventListener('click', () => {
      const c = state.cows.find(x => x.id === btn.dataset.editCow);
      if (!c) return;
      document.querySelector('#cow-form-title').textContent = `Edit Cow: ${c.name}`;
      document.querySelector('#cow-edit-id').value = c.id;
      document.querySelector('#cow-name').value = c.name;
      document.querySelector('#cow-breed').value = c.breed || '';
      document.querySelector('#cow-age').value = c.age || '';
      document.querySelector('#cow-notes').value = c.notes || '';
      document.querySelector('#cow-form').hidden = false;
    })
  );
  list.querySelectorAll('[data-delete-cow]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('cow', btn.dataset.deleteCow))
  );
}

document.querySelector('#show-cow-form')?.addEventListener('click', () => {
  document.querySelector('#cow-form-title').textContent = 'Add Cow';
  document.querySelector('#cow-edit-id').value = '';
  document.querySelector('#cow-form').reset();
  document.querySelector('#cow-form').hidden = false;
});
document.querySelector('#cancel-cow')?.addEventListener('click', () => {
  document.querySelector('#cow-form').reset();
  document.querySelector('#cow-form').hidden = true;
});
document.querySelector('#cow-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const editId = document.querySelector('#cow-edit-id').value;
  const payload = {
    name: document.querySelector('#cow-name').value.trim(),
    breed: document.querySelector('#cow-breed').value.trim(),
    age: document.querySelector('#cow-age').value.trim(),
    notes: document.querySelector('#cow-notes').value.trim(),
  };
  const msgEl = document.querySelector('#cow-delete-status');
  if (state.token) {
    try {
      if (editId) await apiFetch(`/api/cows/${editId}`, { method: 'PUT', body: JSON.stringify(payload) });
      else await apiFetch('/api/cows', { method: 'POST', body: JSON.stringify(payload) });
      e.target.reset();
      e.target.hidden = true;
      await loadCows();
      msgEl.textContent = editId ? 'Cow updated.' : 'Cow saved.';
    } catch (err) {
      msgEl.textContent = err.message;
    }
  } else {
    const cows = getLocalStore('cowcare_cows');
    if (editId) {
      const idx = cows.findIndex(c => c.id === editId);
      if (idx >= 0) cows[idx] = { ...cows[idx], ...payload };
    } else {
      cows.push({ id: String(Date.now()), ...payload, createdAt: new Date().toISOString() });
    }
    setLocalStore('cowcare_cows', cows);
    e.target.reset();
    e.target.hidden = true;
    await loadCows();
  }
});

async function loadHistory() {
  const msgEl = document.querySelector('#history-delete-status');
  msgEl.textContent = '';
  if (state.token) {
    try {
      state.screenings = await apiFetch('/api/screenings');
    } catch (err) {
      msgEl.textContent = err.message;
    }
  } else {
    state.screenings = getLocalStore('cowcare_history').map(h => ({
      id: h.id,
      animal_name: h.cowName,
      condition: h.condition,
      confidence: h.confidence,
      status: h.status,
      message: h.message,
      created_at: h.date,
    }));
  }
  renderHistory();
}

function renderHistory() {
  const list = document.querySelector('#history-list');
  if (!state.screenings.length) {
    list.innerHTML = `<article class="card surface-card"><h3>No health screenings yet</h3><p class="muted">Upload a cow photo on Home to run an AI health screening.</p></article>`;
    return;
  }
  list.innerHTML = state.screenings.map(item => `
    <article class="card surface-card history-card">
      <div>
        <span class="badge ${String(item.status || '').toLowerCase()}">${escapeHtml(item.status)}</span>
        <h3 style="margin:6px 0 2px;">${escapeHtml(item.condition)}</h3>
        <p class="muted" style="margin:0;">${escapeHtml(item.animal_name)} · ${new Date(item.created_at).toLocaleString()}</p>
        <p class="muted" style="margin:4px 0 0;font-size:13px;">${escapeHtml(item.message)}</p>
      </div>
      <div style="display:flex;align-items:center;gap:12px;">
        <strong>${item.confidence != null ? `${Number(item.confidence).toFixed(1)}%` : '—'}</strong>
        <button class="delete-button" data-delete-history="${item.id}" type="button">Delete</button>
      </div>
    </article>
  `).join('');

  list.querySelectorAll('[data-delete-history]').forEach(btn =>
    btn.addEventListener('click', () => openDeleteDialog('history', btn.dataset.deleteHistory))
  );
}

// ==========================================================
// SETTINGS & LOCAL DATA IMPORT
// ==========================================================

function renderSettings() {
  const accEl = document.querySelector('#settings-account-info');
  const importRow = document.querySelector('#import-local-row');
  if (state.token && state.user) {
    accEl.innerHTML = `
      <p><strong>${escapeHtml(state.user.name)}</strong></p>
      <p class="muted">${escapeHtml(state.user.email)}</p>
      ${state.user.farm_name ? `<p class="muted">Farm: ${escapeHtml(state.user.farm_name)}</p>` : ''}
      <div class="form-actions"><button class="delete-button" id="logout-btn" type="button">Sign Out</button></div>
    `;
    document.querySelector('#logout-btn')?.addEventListener('click', () => logoutUser(true));
    const hasLocal = getLocalStore('cowcare_cows').length > 0 || getLocalStore('cowcare_history').length > 0;
    importRow.hidden = !hasLocal;
  } else {
    accEl.innerHTML = `<p class="muted">Not signed in.</p><button class="btn-primary" id="settings-signin-btn-2" type="button">Sign In / Register</button>`;
    document.querySelector('#settings-signin-btn-2')?.addEventListener('click', () => showView('auth'));
    importRow.hidden = true;
  }
}

document.querySelector('#import-local-btn')?.addEventListener('click', async () => {
  const statusEl = document.querySelector('#settings-status');
  try {
    const res = await apiFetch('/api/import-local', {
      method: 'POST',
      body: JSON.stringify({
        cows: getLocalStore('cowcare_cows'),
        history: getLocalStore('cowcare_history'),
      }),
    });
    statusEl.textContent = `Imported ${res.imported_cows} cows and ${res.imported_history} screening records!`;
  } catch (err) {
    statusEl.textContent = err.message;
  }
});

// ==========================================================
// DELETE CONFIRMATION DIALOG
// ==========================================================

const confirmDialog = document.querySelector('#confirm-dialog');
function openDeleteDialog(type, id) {
  state.pendingDelete = { type, id };
  const titles = {
    cow: 'Delete this cow?',
    calf: 'Delete this calf?',
    weight: 'Delete this weight record?',
    feeding: 'Delete this feeding record?',
    reminder: 'Delete this reminder?',
    health: 'Delete this health record?',
    history: 'Delete this screening record?',
  };
  document.querySelector('#confirm-title').textContent = titles[type] || 'Delete this item?';
  document.querySelector('#confirm-message').textContent = 'This action cannot be undone.';
  confirmDialog.showModal();
}

document.querySelector('#confirm-cancel')?.addEventListener('click', () => {
  state.pendingDelete = null;
  confirmDialog.close();
});

document.querySelector('#confirm-delete')?.addEventListener('click', async () => {
  if (!state.pendingDelete) return;
  const { type, id } = state.pendingDelete;
  state.pendingDelete = null;
  confirmDialog.close();

  try {
    if (type === 'calf') {
      await apiFetch(`/api/calves/${id}`, { method: 'DELETE' });
      if (state.activeCalfDetailId === id) {
        document.querySelector('#calf-detail-panel').hidden = true;
        state.activeCalfDetailId = null;
      }
      await loadCalves();
    } else if (type === 'weight') {
      await apiFetch(`/api/weights/${id}`, { method: 'DELETE' });
      if (state.activeCalfDetailId) await openCalfDetail(state.activeCalfDetailId);
    } else if (type === 'feeding') {
      await apiFetch(`/api/feedings/${id}`, { method: 'DELETE' });
      await loadFeedings();
    } else if (type === 'reminder') {
      await apiFetch(`/api/reminders/${id}`, { method: 'DELETE' });
      await loadReminders();
    } else if (type === 'health') {
      await apiFetch(`/api/health-records/${id}`, { method: 'DELETE' });
      await loadHealthRecords();
    } else if (type === 'cow') {
      if (state.token) {
        await apiFetch(`/api/cows/${id}`, { method: 'DELETE' });
      } else {
        setLocalStore('cowcare_cows', getLocalStore('cowcare_cows').filter(c => c.id !== id));
      }
      if (state.selectedCowId === id) {
        state.selectedCowId = '';
        localStorage.removeItem(SELECTED_COW_KEY);
      }
      await loadCows();
    } else if (type === 'history') {
      if (state.token) {
        await apiFetch(`/api/screenings/${id}`, { method: 'DELETE' });
      } else {
        setLocalStore('cowcare_history', getLocalStore('cowcare_history').filter(h => h.id !== id));
      }
      await loadHistory();
    }
  } catch (err) {
    console.error('Delete failed:', err);
  }
});

// ==========================================================
// INITIALIZATION
// ==========================================================

document.querySelector('#theme-toggle')?.addEventListener('click', () => {
  applyTheme(state.theme === 'dark' ? 'light' : 'dark');
});
document.querySelector('#settings-theme-btn')?.addEventListener('click', () => {
  applyTheme(state.theme === 'dark' ? 'light' : 'dark');
});
document.querySelector('#lang-toggle')?.addEventListener('click', () => {
  applyLanguage(state.lang === 'en' ? 'kn' : 'en');
});
document.querySelector('#settings-lang-btn')?.addEventListener('click', () => {
  applyLanguage(state.lang === 'en' ? 'kn' : 'en');
});

applyTheme(state.theme);
applyLanguage(state.lang);
updateAuthUI();
showView(routeFromPath(window.location.pathname));
