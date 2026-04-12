/**
 * NutriHeal Frontend — api.js
 * API Service Layer: bridges frontend UI ↔ backend REST API
 * 
 * Usage:
 *   import { api } from './api.js';
 *   const plan = await api.diet.getPlan();
 * 
 * Falls back gracefully to mock data when backend is offline.
 */

const BASE_URL = 'http://localhost:8000/api';

// ── Token Management ─────────────────────────────────────────
const Auth = {
  getToken: ()    => localStorage.getItem('nutriheal_token'),
  setToken: (tok) => localStorage.setItem('nutriheal_token', tok),
  clearToken: ()  => localStorage.removeItem('nutriheal_token'),
  isLoggedIn: ()  => !!localStorage.getItem('nutriheal_token'),
};

// ── Core HTTP Client ──────────────────────────────────────────
async function request(method, path, body = null, isFormData = false) {
  const token = Auth.getToken();
  const headers = {};

  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (!isFormData && body) headers['Content-Type'] = 'application/json';

  const options = { method, headers };
  if (body) options.body = isFormData ? body : JSON.stringify(body);

  try {
    const res = await fetch(`${BASE_URL}${path}`, options);

    // Handle 401 — only for core auth / profile paths, not action endpoints
    if (res.status === 401) {
      console.error(`[NutriHeal] 401 Unauthorized at ${path}`);
      const authPaths = ['/auth/me', '/auth/register', '/auth/login', '/users/profile'];
      const isAuthRoute = authPaths.some(p => path.startsWith(p));
      
      if (isAuthRoute || !token) {
        console.warn("[NutriHeal] Auth failure on core route. Logging out.");
        Auth.clearToken();
        showToast('⚠️ Session expired. Please login again.', 'error');
        setTimeout(() => navigateTo('screen-welcome'), 2000);
        return null;
      }
      
      // For other endpoints — let caller handle as error
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || 'Access denied. Please ensure you are logged in.');
    }

    const data = await res.json();
    if (!res.ok) {
      const msg = data.detail || data.message || 'Something went wrong';
      throw new Error(msg);
    }
    return data;

  } catch (err) {
    // Network error (backend not running) → use mock data
    if (err.name === 'TypeError' && err.message.includes('fetch')) {
      console.warn(`[NutriHeal] Backend offline. Using mock data for ${path}.`);
      return null;  // caller handles fallback
    }
    showToast(`❌ ${err.message}`, 'error');
    throw err;
  }
}

const get  = (path)        => request('GET',    path);
const post = (path, body)  => request('POST',   path, body);
const put  = (path, body)  => request('PUT',    path, body);
const del  = (path)        => request('DELETE', path);
const postForm = (path, fd) => request('POST',  path, fd, true);


// ══════════════════════════════════════════════════════════════
// API NAMESPACES
// ══════════════════════════════════════════════════════════════

const api = {

  // ── Authentication ─────────────────────────────────────────
  auth: {
    async register(name, email, password, phone) {
      const data = await post('/auth/register', { name, email, password, phone });
      if (data?.access_token) {
        Auth.setToken(data.access_token);
        AppState.user = { id: data.user_id, name: data.name };
      }
      return data;
    },

    async login(email, password, disease = null) {
      const data = await post('/auth/login', { email, password, disease });
      if (data?.access_token) {
        Auth.setToken(data.access_token);
        AppState.user = { id: data.user_id, name: data.name };
      }
      return data;
    },

    logout() {
      Auth.clearToken();
      AppState.user = null;
      navigateTo('screen-welcome');
      showToast('👋 Logged out successfully.', 'info');
    },

    async getMe() {
      return get('/auth/me');
    }
  },

  // ── User Profile ───────────────────────────────────────────
  users: {
    async getProfile() {
      const data = await get('/users/profile');
      return data || MOCK_DATA.profile;
    },

    async updateProfile(profileData) {
      return put('/users/profile', profileData);
    },

    async logHealth(metrics) {
      return post('/users/health-log', metrics);
    },

    async getHealthHistory(days = 7) {
      return get(`/users/health-history?limit=${days}`);
    }
  },

  // ── Symptom Checker ────────────────────────────────────────
  symptoms: {
    async analyze(symptoms, severity = 5, durationHours = 24, notes = '') {
      const result = await post('/symptoms/analyze', {
        symptoms, severity, duration_hours: durationHours, additional_notes: notes
      });
      return result || MOCK_DATA.symptomResult;
    },

    async getHistory() {
      return get('/symptoms/history');
    }
  },

  // ── Diet Planner ───────────────────────────────────────────
  diet: {
    async getPlan(disease_param = null) {
      let url = '/diet/plan';
      if (disease_param) {
        url += `?disease=${encodeURIComponent(disease_param)}`;
      }
      const data = await get(url);
      return data || MOCK_DATA.dietPlan;
    },

    async logFood(foodName, mealType, calories) {
      return post('/diet/food-log', { food_name: foodName, meal_type: mealType, calories });
    },

    async getTodayLog() {
      return get('/diet/food-log/today');
    }
  },

  // ── Health Reports ─────────────────────────────────────────
  reports: {
    async upload(file) {
      const fd = new FormData();
      fd.append('file', file);
      return postForm('/reports/upload', fd);
    },

    async getAll() {
      return get('/reports/');
    },

    async getOne(reportId) {
      return get(`/reports/${reportId}`);
    }
  },

  // ── Emergency ──────────────────────────────────────────────
  emergency: {
    async sendSOS(latitude, longitude, address) {
      return post('/emergency/sos', {
        location: { latitude, longitude, address },
        message: 'SOS - I need immediate help!'
      });
    },

    async addContact(name, phone, relation, isPrimary = false) {
      return post('/emergency/contacts', { name, phone, relation, is_primary: isPrimary });
    },

    async getContacts() {
      const data = await get('/emergency/contacts');
      return data || MOCK_DATA.emergencyContacts;
    }
  },

  // ── Medicine Finder ────────────────────────────────────────
  medicines: {
    async search(query, category = null) {
      const url = `/medicines/search?q=${encodeURIComponent(query)}${category ? `&category=${category}` : ''}`;
      const data = await get(url);
      return data || MOCK_DATA.medicines;
    }
  },

  // ── Chatbot ────────────────────────────────────────────────
  chat: {
    async sendMessage(message, context = null) {
      const data = await post('/chat/message', { message, context });
      return data || { reply: getOfflineChatResponse(message), timestamp: new Date().toISOString() };
    }
  },

  // ── Smart Planner ──────────────────────────────────────────
  planner: {
    async getTodayPlan() {
      return get('/planner/today');
    },

    async addItem(type, title, scheduledAt, description = '', metadata = {}) {
      return post('/planner/', { type, title, scheduled_at: scheduledAt, description, metadata });
    },

    async markComplete(itemId) {
      return request('PATCH', `/planner/${itemId}/complete`);
    }
  },

  // ── Food Scanner ───────────────────────────────────────────
  food: {
    async scan(imageFile, quantityG = 100) {
      const fd = new FormData();
      fd.append('file', imageFile);
      return postForm(`/food/scan?quantity_g=${quantityG}`, fd);
    },

    async lookup(foodName, quantityG = 100) {
      return post('/food/lookup', { food_name: foodName, quantity_g: quantityG });
    }
  }
};


// ══════════════════════════════════════════════════════════════
// APP STATE
// ══════════════════════════════════════════════════════════════

const AppState = {
  user: null,
  profile: null,
  isOnline: true,   // tracks backend connectivity
};


// ══════════════════════════════════════════════════════════════
// MOCK DATA (fallback when backend is offline)
// ══════════════════════════════════════════════════════════════

const MOCK_DATA = {
  profile: {
    name: 'Pooja Sharma', email: 'pooja@nutriheal.app',
    age: 28, gender: 'female', height_cm: 157, weight_kg: 55,
    bmi: 22.3, bmi_category: 'Normal', blood_group: 'A+',
    goal: 'maintain', conditions: ['Vitamin D deficiency'], allergies: []
  },

  symptomResult: {
    assessment: {
      possible_conditions: [
        { disease: 'Viral Fever', confidence: 72, urgency: 'medium', next_steps: ['Rest', 'Paracetamol 500mg', 'Fluids'] }
      ],
      overall_urgency: 'medium',
      general_advice: '🟡 Monitor your symptoms. If they worsen or persist beyond 48 hours, see a doctor.',
      see_doctor_immediately: false
    }
  },

  dietPlan: {
    plan: {
      calorie_target: 1800,
      total_planned_calories: 1840,
      meals: {
        breakfast: { time: '7:30 AM', meal: { name: 'Oats Porridge', cal: 250, p: 8, c: 45, f: 5 } },
        lunch:     { time: '1:00 PM', meal: { name: 'Brown Rice + Dal + Salad', cal: 550, p: 18, c: 90, f: 8 } },
        snack:     { time: '4:30 PM', meal: { name: 'Mixed Nuts', cal: 180, p: 5, c: 7, f: 15 } },
        dinner:    { time: '8:00 PM', meal: { name: 'Palak Paneer + 2 Rotis', cal: 520, p: 22, c: 58, f: 18 } },
      }
    }
  },

  emergencyContacts: [
    { id: 1, name: 'Mom', phone: '+91 98765 43210', relation: 'Mother', is_primary: true }
  ],

  medicines: {
    medicines: [
      { id: 1, name: 'Metformin 500mg', category: 'diabetes', requires_rx: true,
        best_price: { store: '1mg', price: 35 },
        prices: [{ store: 'MedPlus', price: 42 }, { store: '1mg', price: 35 }, { store: 'PharmEasy', price: 39 }] }
    ]
  }
};


// ── Offline chatbot responses ─────────────────────────────────
function getOfflineChatResponse(msg) {
  const m = msg.toLowerCase();
  if (m.includes('hello') || m.includes('hi')) return "Hello! 👋 I'm NutriHeal AI. How can I help?";
  if (m.includes('diet') || m.includes('food')) return '🥗 Check the Diet Planner for your personalized meal plan!';
  if (m.includes('symptom') || m.includes('sick')) return '⚠️ Use the Symptom Checker for AI-guided assessment.';
  if (m.includes('emergency')) return '🚨 Go to Emergency screen and press SOS NOW!';
  return "I'm here to help with your health questions! Try asking about diet, symptoms, or medicines.";
}


// ══════════════════════════════════════════════════════════════
// BACKEND CONNECTIVITY CHECK
// ══════════════════════════════════════════════════════════════

async function checkBackendStatus() {
  try {
    const res = await fetch(`${BASE_URL.replace('/api', '')}/health`, { signal: AbortSignal.timeout(3000) });
    AppState.isOnline = res.ok;
  } catch {
    AppState.isOnline = false;
  }

  const statusEl = document.getElementById('backend-status');
  if (statusEl) {
    statusEl.textContent = AppState.isOnline ? '🟢 Connected' : '🟡 Offline Mode';
    statusEl.className = AppState.isOnline ? 'status-online' : 'status-offline';
  }
}

// Check on load and every 30s
checkBackendStatus();
setInterval(checkBackendStatus, 30000);

// Export for use in app.js
window.api = api;
window.Auth = Auth;
window.AppState = AppState;
