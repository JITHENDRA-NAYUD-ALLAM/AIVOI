import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

export const hcpApi = {
  search: (query) => api.get('/api/hcps', { params: { search: query } }),
  getAll: () => api.get('/api/hcps'),
  getById: (id) => api.get(`/api/hcps/${id}`),
  create: (data) => api.post('/api/hcps', data),
};

export const interactionApi = {
  getAll: (params) => api.get('/api/interactions', { params }),
  getById: (id) => api.get(`/api/interactions/${id}`),
  create: (data) => api.post('/api/interactions', data),
  update: (id, data) => api.put(`/api/interactions/${id}`, data),
  delete: (id) => api.delete(`/api/interactions/${id}`),
};

export const chatApi = {
  sendMessage: (data) => api.post('/api/chat', data),
  summarizeVoice: (data) => api.post('/api/voice/summarize', data),
};

export default api;
