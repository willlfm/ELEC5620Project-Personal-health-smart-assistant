import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
  withCredentials: false
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors (token expired)
api.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401) {
        localStorage.removeItem('access_token');
        window.location.href = '/login';
      }
      return Promise.reject(error);
    }
);

export const authAPI = {
  register: async (userData) => {
    try {
      const processedData = {
        ...userData,
        age: userData.age ? parseInt(userData.age) : null,
        height_cm: userData.height_cm ? parseFloat(userData.height_cm) : null,
        weight_kg: userData.weight_kg ? parseFloat(userData.weight_kg) : null,
      };
      console.log('Sending registration data:', processedData);
      const response = await api.post('/register', processedData);
      console.log('Registration response:', response);
      return response.data;
    } catch (error) {
      console.error('Registration error details:', error.response || error);
      throw error;
    }
  },

  login: async (email, password) => {
    const formData = new FormData();
    formData.append('email', email);
    formData.append('password', password);
    const response = await api.post('/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
    }
    return response.data;
  },

  getCurrentUser: async () => {
    const response = await api.get('/me');
    return response.data;
  },
  
  updateUser: async (userData) => {
    const response = await api.put('/me', userData);
    return response.data;
  },
};

export const agentAPI = {
  diet: async (query) => {
    const response = await api.post('/api/diet', { query });
    return response.data;
  },

  exercise: async (query, userData = null) => {
    const payload = { query };
    if (userData) {
      payload.user_data = userData;
    }
    const response = await api.post('/api/exercise', payload);
    return response.data;
  },

  chat: async (query, userId = null) => {
    const payload = { query };

    if (userId) {
      payload.user_id = userId;
      console.log('[API] Sending chat request with user_id:', userId);
    } else {
      console.log('[API] Sending chat request without user_id (will use JWT)');
    }

    const response = await api.post('/api/chat', payload);
    return response.data;
  },
  
  generateWeeklyPlan: async () => {
    const response = await api.post('/api/generate-weekly-plan');
    return response.data;
  },
  
  getCurrentWeeklyPlan: async () => {
    const response = await api.get('/api/weekly-plan/current');
    return response.data;
  },
  
  getWeeklyPlanHistory: async (limit = 10) => {
    const response = await api.get('/api/weekly-plan/history', {
      params: { limit }
    });
    return response.data;
  },
  
  getWeeklyPlanById: async (planId) => {
    const response = await api.get(`/api/weekly-plan/${planId}`);
    return response.data;
  },
  
  updateExerciseItemCompletion: async (itemId, completed) => {
    const response = await api.patch(`/api/exercise-item/${itemId}/complete`, { completed });
    return response.data;
  },
};

export default api;
