import axios from 'axios';

/**
 * API configuration for the MindSpeak backend
 * Handles authentication tokens and base URL setup
 */

// Base URL for API requests - defaults to localhost for development
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid - clear auth and redirect to login
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API endpoints
export const authAPI = {
  register: (data: { email: string; password: string; username?: string }) =>
    api.post('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),

  logout: () => api.post('/auth/logout'),

  getMe: () => api.get('/auth/me'),

  forgotPassword: (email: string) =>
    api.post('/auth/forgot-password', { email }),

  resetPassword: (token: string, password: string) =>
    api.post('/auth/reset-password', { token, password }),

  validateResetToken: (token: string) =>
    api.post('/auth/validate-reset-token', { token }),
};

// Search filter types
export interface SearchFilters {
  q?: string;
  start_date?: string;
  end_date?: string;
  mood_min?: number;
  mood_max?: number;
  emotions?: string;
  page?: number;
  limit?: number;
}

// Journal entries API endpoints
export const entriesAPI = {
  uploadAudio: (formData: FormData) =>
    api.post('/entries/upload-audio', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  createTextEntry: (content: string) =>
    api.post('/entries/create-text', { content }),

  getEntries: (params?: { page?: number; limit?: number }) =>
    api.get('/entries', { params }),

  searchEntries: (filters: SearchFilters) =>
    api.get('/entries/search', { params: filters }),

  getEntry: (id: number) => api.get(`/entries/${id}`),

  updateEntry: (id: number, data: any) => api.put(`/entries/${id}`, data),

  deleteEntry: (id: number) => api.delete(`/entries/${id}`),

  processEntry: (id: number) => api.post(`/entries/${id}/process`),

  getStats: () => api.get('/entries/stats'),

  getTrash: () => api.get('/entries/trash'),

  hardDeleteAll: () => api.delete('/entries/hard-delete-all'),

  fixStreaks: () => api.post('/entries/fix-streaks'),
};

// User preferences API endpoints
export const userAPI = {
  getProfile: () => api.get('/user/profile'),

  updateProfile: (data: any) => api.put('/user/profile', data),

  getPreferences: () => api.get('/user/preferences'),

  updatePreferences: (data: any) => api.put('/user/preferences', data),

  addGoal: (goalText: string) => api.post('/user/preferences/goals', { text: goalText }),

  removeGoal: (goalId: number) => api.delete(`/user/preferences/goals/${goalId}`),
};

// Analytics API endpoints
export const analyticsAPI = {
  getMoodHistory: (days?: 7 | 30 | 90) =>
    api.get('/analytics/mood-history', { params: { days } }),

  getEmotionTrends: (days?: number) =>
    api.get('/analytics/emotion-trends', { params: { days } }),

  getMoodByWeekday: (days?: number) =>
    api.get('/analytics/mood-by-weekday', { params: { days } }),

  getWordFrequency: (days?: number, limit?: number) =>
    api.get('/analytics/word-frequency', { params: { days, limit } }),
};

// Entity API endpoints
export const entitiesAPI = {
  getEntities: (params?: { type?: 'person' | 'place'; limit?: number }) =>
    api.get('/entities', { params }),

  getEntity: (id: number) =>
    api.get(`/entities/${id}`),

  updateEntity: (id: number, data: { description?: string }) =>
    api.put(`/entities/${id}`, data),

  deleteEntity: (id: number) =>
    api.delete(`/entities/${id}`),

  getSummary: () =>
    api.get('/entities/summary'),

  getEntitiesForEntry: (entryId: number) =>
    api.get(`/entities/entry/${entryId}`),
};

export default api;