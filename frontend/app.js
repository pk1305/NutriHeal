/**
 * NutriHeal — App Logic
 * Handles: navigation, chat AI simulation, file upload, search, dark mode
 */

/* ============================================================
   1. NAVIGATION
============================================================ */
const SCREENS = [
  'screen-welcome', 'screen-dashboard', 'screen-symptoms',
  'screen-diet', 'screen-report', 'screen-emergency',
  'screen-medicine', 'screen-profile', 'screen-food-scanner',
];

function navigateTo(screenId) {
  // Hide all screens
  SCREENS.forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.classList.remove('active');
      el.style.display = 'none';
    }
  });

  // Show target screen
  const target = document.getElementById(screenId);
  if (target) {
    target.style.display = 'flex';
    // Trigger reflow so animation re-runs
    target.offsetHeight;
    target.classList.add('active');
    target.style.flexDirection = 'column';
  }

  // Sync sidebar nav highlight
  syncSidebarNav(screenId);

  // Screen-specific init
  if (screenId === 'screen-dashboard') initDashboard();
  if (screenId === 'screen-symptoms') ensureSidebarContent('sidebar-symptoms');
  if (screenId === 'screen-diet') { ensureSidebarContent('sidebar-diet'); updateDietBasedOnTime(); }
  if (screenId === 'screen-report') ensureSidebarContent('sidebar-report');
  if (screenId === 'screen-medicine') ensureSidebarContent('sidebar-medicine');
  if (screenId === 'screen-profile') ensureSidebarContent('sidebar-profile');
}

function syncSidebarNav(screenId) {
  const navMap = {
    'screen-dashboard': 0,
    'screen-symptoms': 1,
    'screen-diet': 2,
    'screen-report': 3,
    'screen-medicine': 4,
    'screen-emergency': 5,
  };
  // Update all sidebars
  document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
  const idx = navMap[screenId];
  if (idx !== undefined) {
    document.querySelectorAll('.nav-item').forEach((item, i) => {
      if (i % 7 === idx) item.classList.add('active');
    });
  }
}

/* ── Inject sidebar HTML into secondary screens ── */
function ensureSidebarContent(sidebarId) {
  const sidebar = document.getElementById(sidebarId);
  if (!sidebar || sidebar.innerHTML.trim() !== '') return;

  const navHTML = `
    <div class="sidebar-logo">
      <div class="logo-icon small">
        <svg width="20" height="20" viewBox="0 0 32 32" fill="none">
          <path d="M16 2C8.268 2 2 8.268 2 16s6.268 14 14 14 14-6.268 14-14S23.732 2 16 2z" fill="url(#lg_${sidebarId})"/>
          <path d="M16 8v8M12 12h8" stroke="white" stroke-width="2.5" stroke-linecap="round"/>
          <defs><linearGradient id="lg_${sidebarId}" x1="2" y1="2" x2="30" y2="30" gradientUnits="userSpaceOnUse"><stop stop-color="#4A90E2"/><stop offset="1" stop-color="#50C9A3"/></linearGradient></defs>
        </svg>
      </div>
      <span>NutriHeal</span>
    </div>
    <ul class="nav-links">
      <li class="nav-item" onclick="setActiveNav(this); navigateTo('screen-dashboard')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
        <span>Dashboard</span>
      </li>
      <li class="nav-item" onclick="setActiveNav(this); navigateTo('screen-symptoms')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
        <span>Symptom Checker</span>
      </li>
      <li class="nav-item" onclick="setActiveNav(this); navigateTo('screen-diet')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z"/><path d="M12 6v6l4 2"/></svg>
        <span>Diet Planner</span>
      </li>
      <li class="nav-item" onclick="setActiveNav(this); navigateTo('screen-report')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
        <span>Reports</span>
      </li>
      <li class="nav-item" onclick="setActiveNav(this); navigateTo('screen-medicine')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7z"/></svg>
        <span>Medicine Finder</span>
      </li>
      <li class="nav-item emergency-nav" onclick="setActiveNav(this); navigateTo('screen-emergency')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
        <span>Emergency</span>
      </li>
    </ul>
    <div class="sidebar-bottom">
      <div class="nav-item" onclick="navigateTo('screen-profile')">
        <img src="avatar_pooja.png" alt="Profile" class="nav-avatar" />
        <span>Pooja</span>
      </div>
    </div>
  `;
  sidebar.innerHTML = navHTML;
  sidebar.classList.add('sidebar');
}

function setActiveNav(clicked) {
  const parent = clicked.closest('.nav-links') || clicked.closest('.sidebar');
  if (parent) {
    parent.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
  }
  clicked.classList.add('active');
}

function toggleSidebar() {
  const sidebar = document.querySelector('#screen-dashboard .sidebar');
  if (sidebar) sidebar.classList.toggle('open');
}

/* ============================================================
   2. DASHBOARD
============================================================ */
function initDashboard() {
  setTimeGreeting();
  updateDietBasedOnTime();
}

function setTimeGreeting() {
  const el = document.getElementById('time-greeting');
  if (!el) return;
  const h = new Date().getHours();
  if (h >= 5 && h < 12) el.textContent = 'Good Morning, ☀️';
  else if (h >= 12 && h < 17) el.textContent = 'Good Afternoon, 🌤️';
  else if (h >= 17 && h < 21) el.textContent = 'Good Evening, 🌇';
  else el.textContent = 'Good Night, 🌙';
}

function updateDietBasedOnTime() {
  const h = new Date().getHours();
  const cards = document.querySelectorAll('#screen-diet .meal-card');
  if (cards.length !== 4) return;

  let currentIndex = 0;
  if (h >= 0 && h < 11) currentIndex = 0; // Breakfast
  else if (h >= 11 && h < 15) currentIndex = 1; // Lunch
  else if (h >= 15 && h < 19) currentIndex = 2; // Snack
  else currentIndex = 3; // Dinner

  cards.forEach((card, index) => {
    const badge = card.querySelector('.meal-status-badge');
    if (!badge) return;

    badge.className = 'meal-status-badge';

    if (index < currentIndex) {
      badge.classList.add('completed');
      badge.textContent = '✓ Done';
      card.style.border = '';
      card.style.background = '';
    } else if (index === currentIndex) {
      badge.classList.add('ongoing');
      badge.innerHTML = '⏱️ Ongoing';
      card.style.border = '2px solid var(--primary)';
      card.style.background = '#f0faff';
    } else {
      badge.classList.add('upcoming');
      badge.textContent = 'Upcoming';
      card.style.border = '';
      card.style.background = '';
    }
  });
}

/* ============================================================
   3. SYMPTOM CHECKER CHAT
============================================================ */
const AI_RESPONSES = {
  'Headache': [
    'I see you have a headache. How long has it been going on? Less than a day, or more?',
    'Is the pain throbbing, pressing, or sharp? Does it affect one side or both?',
    'On a scale of 1–10, how would you rate the pain right now?'
  ],
  'Fever': [
    'I see. Do you know your current temperature? If not, how long have you had the fever?',
    'Are you experiencing chills, sweating, or body aches along with the fever?',
    'Have you traveled anywhere in the past 2 weeks or been around someone sick?'
  ],
  'Cough': [
    'Is it a dry cough or a productive one (with mucus)? What color is the mucus if any?',
    'How long have you been coughing? Is it worse at night or in the morning?',
    'Do you have any breathing difficulty or chest tightness along with the cough?'
  ],
  'default': [
    'I understand. Can you tell me more about when these symptoms started?',
    'Are there any other symptoms accompanying this? For example, nausea or dizziness?',
    'Have you taken any medication for this already? How long have you been experiencing it?'
  ]
};

let chatState = { symptom: null, questionIndex: 0, waitingForResponse: false };

function selectSymptom(btn, symptom) {
  if (chatState.waitingForResponse) return;

  // Mark selected chip
  document.querySelectorAll('.chip').forEach(c => c.classList.remove('selected'));
  btn.classList.add('selected');

  chatState.symptom = symptom;
  chatState.questionIndex = 0;

  // User bubble
  addUserBubble(symptom);

  // Remove chips after selection
  setTimeout(() => {
    const chips = document.getElementById('symptom-chips');
    if (chips) { chips.style.opacity = '0'; chips.style.transition = '0.3s'; setTimeout(() => chips.remove(), 300); }
  }, 400);

  // AI response
  setTimeout(() => {
    const responses = AI_RESPONSES[symptom] || AI_RESPONSES['default'];
    showTypingThenMessage(responses[0]);
    chatState.questionIndex = 1;
  }, 800);
}

function sendSymptomMessage() {
  const input = document.getElementById('symptom-input');
  if (!input || !input.value.trim() || chatState.waitingForResponse) return;

  const text = input.value.trim();
  input.value = '';

  addUserBubble(text);

  const responses = chatState.symptom
    ? (AI_RESPONSES[chatState.symptom] || AI_RESPONSES['default'])
    : AI_RESPONSES['default'];

  if (chatState.questionIndex < responses.length) {
    showTypingThenMessage(responses[chatState.questionIndex]);
    chatState.questionIndex++;
  } else {
    // Final assessment
    setTimeout(() => {
      showTypingThenMessage(
        `Based on your responses, this seems like a mild case that may not require emergency care. 
        I recommend: rest, hydration, and monitoring your symptoms for 24 hours. 
        If symptoms worsen, please consult a doctor. Would you like me to recommend a nearby clinic? 🏥`,
        true
      );
    }, 1000);
  }
}

function addUserBubble(text) {
  const messages = document.getElementById('chat-messages');
  const bubble = document.createElement('div');
  bubble.className = 'chat-bubble user-bubble';
  bubble.innerHTML = `
    <div class="bubble-content">
      <p>${escapeHTML(text)}</p>
      <span class="bubble-time">Just now</span>
    </div>
  `;
  messages.appendChild(bubble);
  scrollChatToBottom();
}

function showTypingThenMessage(text, showActions = false) {
  chatState.waitingForResponse = true;
  const messages = document.getElementById('chat-messages');

  // Typing indicator
  const typing = document.createElement('div');
  typing.className = 'chat-bubble ai-bubble';
  typing.id = 'typing-indicator';
  typing.innerHTML = `
    <div class="ai-avatar">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83"/></svg>
    </div>
    <div class="bubble-content">
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    </div>
  `;
  messages.appendChild(typing);
  scrollChatToBottom();

  // Replace with real message
  setTimeout(() => {
    typing.remove();
    const bubble = document.createElement('div');
    bubble.className = 'chat-bubble ai-bubble';
    bubble.innerHTML = `
      <div class="ai-avatar">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83"/></svg>
      </div>
      <div class="bubble-content">
        <p>${text}</p>
        <span class="bubble-time">Just now</span>
      </div>
    `;
    messages.appendChild(bubble);

    if (showActions) {
      const actions = document.createElement('div');
      actions.className = 'symptom-chips';
      actions.style.marginTop = '8px';
      actions.innerHTML = `
        <button class="chip" onclick="navigateTo('screen-medicine')">💊 Find Medicine</button>
        <button class="chip" onclick="navigateTo('screen-diet')">🥗 Check Diet</button>
        <button class="chip" onclick="window.alert('Finding clinics near Noida…')">🏥 Find Clinic</button>
      `;
      messages.appendChild(actions);
    }

    scrollChatToBottom();
    chatState.waitingForResponse = false;
  }, 1500 + Math.random() * 600);
}

function scrollChatToBottom() {
  const messages = document.getElementById('chat-messages');
  if (messages) setTimeout(() => { messages.scrollTop = messages.scrollHeight; }, 50);
}

function escapeHTML(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/* ============================================================
   4. DIET TABS
============================================================ */
function setDietTab(btn, tab) {
  document.querySelectorAll('.diet-tab').forEach(t => t.classList.remove('active'));
  btn.classList.add('active');
  // In a real app you'd show/hide different content here
}

/* ============================================================
   5. FILE UPLOAD
============================================================ */
function triggerFileInput() {
  document.getElementById('file-input').click();
}

function handleDragOver(e) {
  e.preventDefault();
  document.getElementById('upload-zone').classList.add('drag-over');
}

function handleDragLeave(e) {
  document.getElementById('upload-zone').classList.remove('drag-over');
}

function handleDrop(e) {
  e.preventDefault();
  const zone = document.getElementById('upload-zone');
  zone.classList.remove('drag-over');
  const files = e.dataTransfer.files;
  if (files.length) processFile(files[0]);
}

function handleFileSelect(e) {
  if (e.target.files.length) processFile(e.target.files[0]);
}

function processFile(file) {

  const allowedTypes = ['image/jpeg', 'image/png'];

  if (!allowedTypes.includes(file.type)) {

    showToast(
      "Upload JPG or PNG food image",
      "error"
    );

    return;

  }

  showToast(
    "Scanning food...",
    "info"
  );

  scanFoodImage(file);

}

function analyzeReport(file, zone) {
  // Show uploading state
  zone.innerHTML = `
    <div class="upload-icon" style="color: var(--primary)">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
        <path d="M12 22C6.477 22 2 17.523 2 12S6.477 2 12 2s10 4.477 10 10-4.477 10-10 10z" stroke-dasharray="6 4" stroke-dashoffset="0">
          <animateTransform attributeName="transform" type="rotate" from="0 12 12" to="360 12 12" dur="1.2s" repeatCount="indefinite"/>
        </path>
      </svg>
    </div>
    <h3 class="upload-title">Analyzing report…</h3>
    <p class="upload-sub">${file.name} · ${(file.size / 1024).toFixed(0)} KB</p>
  `;

  // Simulate analysis
  setTimeout(() => {
    zone.innerHTML = `
      <div class="upload-icon" style="color: var(--success)">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
          <polyline points="20 6 9 17 4 12"/>
        </svg>
      </div>
      <h3 class="upload-title">Analysis Complete!</h3>
      <p class="upload-sub">${file.name} processed successfully</p>
      <button class="btn-outline" onclick="triggerFileInput()">Upload Another</button>
    `;
    showToast('✅ Report analyzed successfully!', 'success');
  }, 2800);
}

/* ============================================================
   6. MEDICINE SEARCH & FILTER
============================================================ */
function filterMedicines(query) {
  const cards = document.querySelectorAll('.medicine-card');
  const q = query.toLowerCase().trim();
  cards.forEach(card => {
    const name = card.dataset.name.toLowerCase();
    card.style.display = (q === '' || name.includes(q)) ? '' : 'none';
  });
}

function setMedCategory(btn, category) {
  document.querySelectorAll('.m-chip').forEach(c => c.classList.remove('active'));
  btn.classList.add('active');

  const cards = document.querySelectorAll('.medicine-card');
  cards.forEach(card => {
    if (category === 'all' || card.dataset.category === category) {
      card.style.display = '';
      card.style.animation = 'fadeSlideIn 0.25s ease both';
    } else {
      card.style.display = 'none';
    }
  });
}

/* ============================================================
   7. EMERGENCY SOS
============================================================ */
let sosTimer = null;
let sosProgress = 0;

const sosBtn = document.getElementById('sos-btn');
if (sosBtn) {
  sosBtn.addEventListener('mousedown', startSOS);
  sosBtn.addEventListener('touchstart', startSOS, { passive: true });
  sosBtn.addEventListener('mouseup', cancelSOS);
  sosBtn.addEventListener('mouseleave', cancelSOS);
  sosBtn.addEventListener('touchend', cancelSOS);
}

function startSOS() {
  sosProgress = 0;
  const btn = document.getElementById('sos-btn');
  if (!btn) return;
  btn.querySelector('.sos-sub').textContent = 'Hold…';

  sosTimer = setInterval(() => {
    sosProgress += 100;
    const pct = Math.min((sosProgress / 3000) * 100, 100);
    btn.style.background = `conic-gradient(rgba(255,255,255,0.3) ${pct}%, transparent ${pct}%), linear-gradient(135deg, #E85D5D, #C0392B)`;

    if (sosProgress >= 3000) {
      clearInterval(sosTimer);
      triggerSOS();
    }
  }, 100);
}

function cancelSOS() {
  if (sosTimer) clearInterval(sosTimer);
  const btn = document.getElementById('sos-btn');
  if (btn) {
    btn.style.background = '';
    btn.querySelector('.sos-sub').textContent = 'Hold to call';
  }
}

function triggerSOS() {
  cancelSOS();
  showToast('🚨 SOS Alert sent! Emergency contacts notified.', 'emergency', 5000);
  const btn = document.getElementById('sos-btn');
  if (btn) {
    btn.querySelector('.sos-text').textContent = '📡';
    btn.querySelector('.sos-sub').textContent = 'Alerting…';
    setTimeout(() => {
      btn.querySelector('.sos-text').textContent = 'SOS';
      btn.querySelector('.sos-sub').textContent = 'Hold to call';
    }, 4000);
  }
}

function quickCall(type) {
  const numbers = { ambulance: '108', police: '100', doctor: '+91 98765 00100' };
  showToast(`📞 Dialing ${numbers[type]}…`, 'info');
}

/* ============================================================
   8. DARK MODE
============================================================ */
function toggleDarkMode(checkbox) {
  document.body.classList.toggle('dark-mode', checkbox.checked);
  localStorage.setItem('nutriheal-dark', checkbox.checked);
}

/* ============================================================
   9. TOAST NOTIFICATIONS
============================================================ */
function showToast(message, type = 'info', duration = 3500) {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.style.cssText = `
      position: fixed; bottom: 24px; right: 24px; z-index: 9999;
      display: flex; flex-direction: column; gap: 10px;
    `;
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  const colors = {
    success: { bg: '#EAF7EB', border: '#4CAF50', text: '#2E7D32' },
    error: { bg: '#FFEAEA', border: '#E85D5D', text: '#C62828' },
    emergency: { bg: '#FFEAEA', border: '#E85D5D', text: '#C62828' },
    info: { bg: '#EBF4FF', border: '#4A90E2', text: '#1565C0' }
  };
  const c = colors[type] || colors.info;

  toast.style.cssText = `
    background: ${c.bg}; border: 1.5px solid ${c.border}; color: ${c.text};
    padding: 12px 18px; border-radius: 12px;
    font-size: 14px; font-weight: 600; font-family: 'Inter', sans-serif;
    box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    animation: toastIn 0.3s ease both;
    max-width: 360px;
  `;
  toast.textContent = message;

  const style = document.createElement('style');
  style.textContent = `@keyframes toastIn { from { opacity:0; transform:translateY(12px) scale(0.96); } to { opacity:1; transform:translateY(0) scale(1); } }`;
  document.head.appendChild(style);

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

/* ============================================================
   10. INIT
============================================================ */
document.addEventListener('DOMContentLoaded', () => {
  // Restore dark mode preference
  const dark = localStorage.getItem('nutriheal-dark') === 'true';
  if (dark) {
    document.body.classList.add('dark-mode');
    const toggle = document.getElementById('toggle-dark');
    if (toggle) toggle.checked = true;
  }

  // Set greeting on load
  setTimeGreeting();

  // Show welcome screen
  navigateTo('screen-welcome');

  // Animate progress bars after delay
  setTimeout(() => {
    document.querySelectorAll('.progress-fill').forEach(bar => {
      const target = bar.style.width;
      bar.style.width = '0';
      setTimeout(() => { bar.style.width = target; }, 100);
    });
  }, 500);

  // Keyboard shortcut: Escape to go back to dashboard
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const activeScreen = document.querySelector('.screen.active');
      if (activeScreen && activeScreen.id !== 'screen-dashboard' && activeScreen.id !== 'screen-welcome') {
        navigateTo('screen-dashboard');
      }
    }
  });

  console.log('%cNutriHeal 🏥 — Hospital at Home', 'font-size:18px; font-weight:bold; color:#4A90E2;');
  console.log('%cBuilt with ❤️ for Pooja', 'color:#50C9A3; font-size:13px;');
});

/* ============================================================
   11. AUTH MODAL (Register / Login)
============================================================ */
function showRegisterModal() {
  document.getElementById('form-login').style.display = 'none';
  document.getElementById('form-register').style.display = '';
  document.getElementById('auth-modal').style.display = 'flex';
}

function showLoginModal() {
  document.getElementById('form-login').style.display = '';
  document.getElementById('form-register').style.display = 'none';
  document.getElementById('auth-modal').style.display = 'flex';
}

function closeModal() {
  document.getElementById('auth-modal').style.display = 'none';
}

function closeAuthModal(e) {
  if (e.target.id === 'auth-modal') closeModal();
}

function switchToRegister() {
  document.getElementById('form-login').style.display = 'none';
  document.getElementById('form-register').style.display = '';
}

function switchToLogin() {
  document.getElementById('form-login').style.display = '';
  document.getElementById('form-register').style.display = 'none';
}

async function handleLogin() {
  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;
  const diseaseDrop = document.getElementById('login-disease');
  const disease = diseaseDrop ? diseaseDrop.value.trim() : null;
  const btn = document.querySelector('#form-login .btn-primary');

  if (!email || !password) { showToast('⚠️ Please fill in all fields.', 'error'); return; }

  // Loading state
  btn.textContent = 'Signing in...';
  btn.disabled = true;

  try {
    // Try real backend first
    const result = window.api ? await window.api.auth.login(email, password, disease) : null;
    if (result) {
      closeModal();
      showToast(`✅ Welcome back, ${result.name}!`, 'success');
      navigateTo('screen-dashboard');
      return;
    }
    // Backend offline → demo mode
    closeModal();
    showToast(`✅ Welcome back! (Demo mode)`, 'success');
    navigateTo('screen-dashboard');
  } catch {
    showToast('❌ Login failed. Check your email/password.', 'error');
  } finally {
    btn.textContent = 'Sign In';
    btn.disabled = false;
  }
}

async function handleRegister() {
  const name = document.getElementById('reg-name').value.trim();
  const email = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;
  const phone = document.getElementById('reg-phone').value.trim();
  const btn = document.querySelector('#form-register .btn-primary');

  // Validate
  if (!name) { showToast('⚠️ Please enter your name.', 'error'); return; }
  if (!email) { showToast('⚠️ Please enter your email.', 'error'); return; }
  if (!password) { showToast('⚠️ Please enter a password.', 'error'); return; }
  if (password.length < 8) { showToast('⚠️ Password must be at least 8 characters.', 'error'); return; }

  // Loading state
  btn.textContent = 'Creating account...';
  btn.disabled = true;

  try {
    // Try real backend first
    const result = window.api ? await window.api.auth.register(name, email, password, phone || null) : null;
    if (result) {
      closeModal();
      showToast(`🎉 Welcome to NutriHeal, ${result.name}!`, 'success');
      navigateTo('screen-dashboard');
      return;
    }
    // Backend offline → demo mode fallback
    closeModal();
    showToast(`🎉 Welcome, ${name}! (Demo mode — start backend for full access)`, 'success');
    navigateTo('screen-dashboard');
  } catch {
    showToast('❌ Registration failed. Please try again.', 'error');
  } finally {
    btn.textContent = 'Create Account';
    btn.disabled = false;
  }
}

/* ── Wire sign-out button in profile settings ── */
document.addEventListener('DOMContentLoaded', () => {
  // Sign out button is rendered dynamically; use event delegation
  document.addEventListener('click', (e) => {
    const item = e.target.closest('.danger-item');
    if (item && item.querySelector('.settings-icon')?.textContent === '🚪') {
      if (window.api) {
        window.api.auth.logout();
      } else {
        navigateTo('screen-welcome');
      }
    }
  });
}); async function scanFoodImage(file, disease = "diabetes") {

  const formData = new FormData();

  formData.append("image", file);
  formData.append("disease", disease);

  try {

    const response = await fetch(
      "http://localhost:8000/scan-food",
      {
        method: "POST",
        body: formData
      }
    );

    const result = await response.json();

    showToast(
      "Food detected: " +
      result.food +
      " | Advice: " +
      result.advice,
      "success"
    );

  } catch (error) {

    showToast(
      "Scanner failed. Is backend running?",
      "error"
    );

  }

}
document.getElementById("scanBtn")?.addEventListener("click", async () => {

  const file =
    document.getElementById("imageUpload").files[0];

  const disease =
    document.getElementById("diseaseSelect").value;

  if (!file) {

    showToast("Please upload image first", "error");

    return;

  }

  const formData = new FormData();

  formData.append("image", file);

  formData.append("disease", disease);

  try {

    const response =
      await fetch(
        "http://localhost:8000/scan-food",
        {
          method: "POST",
          body: formData
        }
      );

    const result =
      await response.json();

    showToast(
      "Food detected: " +
      result.food +
      " | Advice: " +
      result.advice,
      "success"
    );

  } catch (error) {

    console.error(error);

    showToast(
      "Scanner failed — backend not connected",
      "error"
    );

  }

});

async function startCamera() {
  const video = document.getElementById("cameraPreview");
  video.style.display = "block";
  document.getElementById("btn-capture").style.display = "inline-block";
  document.getElementById("btn-start-camera").style.display = "none";

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = stream;
  } catch (err) {
    console.error("Camera error:", err);
    showToast("Could not access camera", "error");
  }
}

async function captureAndScan() {
  const video = document.getElementById("cameraPreview");
  const canvas = document.getElementById("cameraCanvas");

  if (!video.srcObject) {
    showToast("Camera not started", "error");
    return;
  }

  // Set canvas size to video frame size
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  // Draw current frame to canvas
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  showToast("Scanning food...", "info");

  // Convert canvas to Blob
  canvas.toBlob(async (blob) => {
    const formData = new FormData();
    formData.append("image", blob, "scan.jpg");

    // We should pick the disease parameter that the backend requires.
    // It's available on the DOM at #diseaseSelect
    const diseaseElement = document.getElementById("diseaseSelect");
    const disease = diseaseElement ? diseaseElement.value : "diabetes";
    formData.append("disease", disease);

    try {
      const response = await fetch("http://localhost:8000/api/food/scan-food", {
        method: "POST",
        body: formData,
        // No Content-Type header; fetch sets it automatically for FormData
        // No Auth token as original backend endpoint doesn't require Depends(get_current_user)
      });

      const result = await response.json();
      if (response.ok) {
        document.getElementById("scan-result").style.display = "block";
        document.getElementById("scan-food-name").innerText = result.food ? result.food.toUpperCase() : "Unknown";
        document.getElementById("scan-advice").innerText = result.advice || "No specific advice found.";
        showToast("Food analyzed successfully!", "success");
      } else {
        showToast("Error: " + (result.detail || "Scan failed"), "error");
      }
    } catch (error) {
      console.error(error);
      showToast("Backend connection failed", "error");
    }
  }, "image/jpeg", 0.9);
}

document.addEventListener("DOMContentLoaded", () => {

  const scanBtn =
    document.getElementById("scanBtn");

  if (!scanBtn) return;

  scanBtn.addEventListener("click", async () => {

    const file =
      document.getElementById("imageUpload").files[0];

    const disease =
      document.getElementById("diseaseSelect").value;

    if (!file) {

      showToast(
        "Please upload an image first",
        "error"
      );

      return;

    }

    const formData =
      new FormData();

    formData.append(
      "image",
      file
    );

    formData.append(
      "disease",
      disease
    );

    try {

      const response =
        await fetch(
          "http://localhost:8000/scan-food",
          {
            method: "POST",
            body: formData
          }
        );

      const result =
        await response.json();

      showToast(
        "Food detected: " +
        result.food +
        " | Advice: " +
        result.advice,
        "success"
      );

    } catch (error) {

      console.error(error);

      showToast(
        "Scanner failed — backend not reachable",
        "error"
      );

    }

  });

});
window.quickCall = async function (type) {

  try {

    const response = await fetch(
      "http://localhost:8000/api/emergency/send-emergency-sms",
      {
        method: "POST"
      }
    );

    const data = await response.json();

    alert(data.message || "Emergency alert processed");

  } catch (error) {

    console.error(error);

    alert("Emergency SMS failed to send");

  }

};// ── DIET PLANNER ENGINE ────────────────────────────────────────

window.generateDiet = async function generateDiet() {
  const diseaseEl = document.getElementById("diet-disease-input");
  const statusEl = document.getElementById("diet-generation-status");
  const container = document.getElementById("diet-meals-container");
  
  const disease = diseaseEl ? diseaseEl.value : "";
  
  if (statusEl) statusEl.innerText = "⏳ Generating AI meal plan...";
  if (container) container.innerHTML = `<div style="padding:20px; text-align:center;">Working on it...</div>`;

  try {
    const response = await window.api.diet.getPlan(disease);
    const planObj = response.plan || response;
    
    if (statusEl) statusEl.innerText = "✅ Custom meal plan generated successfully!";
    renderDietPlan(planObj);
  } catch (error) {
    if (statusEl) statusEl.innerText = "❌ Failed to generate meal plan: " + error.message;
  }
}

function renderDietPlan(plan) {
  const container = document.getElementById("diet-meals-container");
  if (!container) return;
  
  let html = `<div class="meal-timeline">`;
  
  const icons = {
    breakfast: '🌅', lunch: '☀️', snack: '🍵', dinner: '🌙'
  };

  const mealMap = plan.meals || {};
  
  for (const [mealType, details] of Object.entries(mealMap)) {
    const meal = details.meal;
    html += `
      <div class="meal-card">
        <div class="meal-time-marker">
          <span class="meal-time">${details.time}</span>
          <div class="time-dot ${mealType}-dot"></div>
          <div class="time-line"></div>
        </div>
        <div class="meal-details">
          <div class="meal-header">
            <div class="meal-icon ${mealType}-icon">${icons[mealType] || '🍽️'}</div>
            <div>
               <h4 class="meal-title" style="text-transform: capitalize;">${mealType}</h4>
               <span class="meal-calories">${meal.cal} kcal</span>
            </div>
            <span class="meal-status-badge">AI Planned</span>
          </div>
          <div class="meal-items">
            <div class="meal-item">
              <span class="food-name">${meal.name}</span>
              <div class="food-macros">
                 <span class="macro carbs">Carbs ${meal.c || 0}g</span>
                 <span class="macro protein">Protein ${meal.p || 0}g</span>
                 <span class="macro fat">Fat ${meal.f || 0}g</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;
  }
  
  html += `</div>`;
  
  if (plan.notes && plan.notes.length > 0) {
    html += `<div style="margin-top: 20px; padding: 15px; background: #eef2ff; border-radius: 8px; border-left: 4px solid #6366f1;">
      <strong>👩‍⚕️ Health Advice:</strong>
      <ul style="margin: 10px 0 0 20px; color: #4338ca; font-size: 0.95rem;">
        ${plan.notes.map(n => `<li>${n}</li>`).join('')}
      </ul>
    </div>`;
  }

  container.innerHTML = html;
  
  const calBadge = document.querySelector('.calorie-badge');
  if (calBadge && plan.total_planned_calories) {
     calBadge.innerHTML = `🔥 ${plan.total_planned_calories} / ${plan.calorie_target || 2000} kcal`;
  }
}
