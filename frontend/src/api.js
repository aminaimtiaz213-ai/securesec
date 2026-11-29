import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default api;

export const auth = {
  login: (email, password, mfa_token) => api.post('/auth/login', { email, password, mfa_token }),
  register: (data) => api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

export const dashboard = {
  stats: () => api.get('/dashboard/stats'),
};

export const passwords = {
  list: (params) => api.get('/vault/passwords', { params }),
  create: (data) => api.post('/vault/passwords', data),
  reveal: (id) => api.get(`/vault/passwords/${id}/reveal`),
  generate: (length = 16) => api.post('/vault/passwords/generate', { length }),
  delete: (id) => api.delete(`/vault/passwords/${id}`),
};

export const files = {
  list: () => api.get('/vault/files'),
  upload: (formData) => api.post('/vault/files/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
};

export const chat = {
  send: (message) => api.post('/chat', { message }),
  history: () => api.get('/chat/history'),
};

export const phishing = {
  analyze: (input_type, content) => api.post('/phishing/analyze', { input_type, content }),
  reports: () => api.get('/phishing/reports'),
};

export const incidents = {
  list: () => api.get('/incidents'),
  create: (data) => api.post('/incidents', data),
};

export const awareness = {
  tips: () => api.get('/awareness/tips'),
  quizzes: () => api.get('/awareness/quizzes'),
  getQuiz: (id) => api.get(`/awareness/quizzes/${id}`),
  submit: (id, answers) => api.post(`/awareness/quizzes/${id}/submit`, { answers }),
};

export const audit = {
  logs: (params) => api.get('/audit', { params }),
};

export const analytics = {
  loginLogs: () => api.get('/analytics/login-logs'),
};
