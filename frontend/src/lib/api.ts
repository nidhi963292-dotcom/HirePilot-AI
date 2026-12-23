import axios from 'axios';
import Cookies from 'js-cookie';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor: attach JWT from cookie
api.interceptors.request.use((config) => {
  const token = Cookies.get('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Response interceptor: handle 401 (redirect to login)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      Cookies.remove('access_token');
      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// ---- Typed API helpers ----

export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (email: string, password: string, full_name: string) =>
    api.post('/auth/register', { email, password, full_name }),
  me: () => api.get('/auth/me'),
};

export const profileApi = {
  get: () => api.get('/profile'),
  update: (data: Record<string, unknown>) => api.put('/profile', data),
  uploadResume: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/profile/resume', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export const jobsApi = {
  search: (params: Record<string, unknown>) => api.get('/jobs/search', { params }),
  getById: (id: string) => api.get(`/jobs/${id}`),
  save: (jobId: string) => api.post('/saved-jobs', { job_id: jobId }),
  unsave: (savedJobId: string) => api.delete(`/saved-jobs/${savedJobId}`),
  getSaved: (params?: Record<string, unknown>) => api.get('/saved-jobs', { params }),
};

export const recommendationsApi = {
  get: (limit = 3) => api.get('/recommendations', { params: { limit } }),
};

export const preferencesApi = {
  get: () => api.get('/preferences'),
  update: (data: Record<string, unknown>) => api.put('/preferences', data),
};

export const agentApi = {
  chat: (message: string, conversationId?: string) =>
    api.post('/agent/chat', { message, conversation_id: conversationId }),
  history: (conversationId: string) =>
    api.get(`/agent/conversations/${conversationId}`),
};

export const evaluationsApi = {
  get: () => api.get('/evaluations'),
};
