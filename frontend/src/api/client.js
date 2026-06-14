import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const client = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Token management
let authToken = null;

export const setAuthToken = (token) => {
  authToken = token;
  if (token) {
    client.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete client.defaults.headers.common['Authorization'];
  }
};

// Auto-fetch token on first load
export const ensureAuth = async () => {
  if (authToken) return authToken;

  try {
    const response = await axios.post(`${API_BASE_URL}/api/v1/auth/token`, null, {
      params: { username: 'admin', password: 'marketbot' },
    });
    const token = response.data?.data?.access_token;
    if (token) {
      setAuthToken(token);
      return token;
    }
  } catch (err) {
    console.error('Auth failed:', err);
  }
  return null;
};

// Request interceptor — ensure auth
client.interceptors.request.use(async (config) => {
  if (!authToken) {
    await ensureAuth();
  }
  if (authToken) {
    config.headers.Authorization = `Bearer ${authToken}`;
  }
  return config;
});

// Response interceptor — handle errors
client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      authToken = null;
      ensureAuth();
    }
    return Promise.reject(error);
  }
);

// --- API functions ---

// Keywords
export const researchKeywords = (topic, limit = 20) =>
  client.post('/keywords/research', { topic, limit }).then((r) => r.data);

export const listKeywords = (params = {}) =>
  client.get('/keywords/', { params }).then((r) => r.data);

// Briefs
export const generateBrief = (keywordId, targetAudience = 'general') =>
  client.post('/briefs/generate', { keyword_id: keywordId, target_audience: targetAudience }).then((r) => r.data);

export const listBriefs = (params = {}) =>
  client.get('/briefs/', { params }).then((r) => r.data);

export const getBrief = (id) =>
  client.get(`/briefs/${id}`).then((r) => r.data);

export const updateBriefStatus = (id, status) =>
  client.patch(`/briefs/${id}/status`, { status }).then((r) => r.data);

// Reports
export const generateReport = () =>
  client.post('/reports/generate').then((r) => r.data);

export const listReports = (params = {}) =>
  client.get('/reports/', { params }).then((r) => r.data);

export default client;
