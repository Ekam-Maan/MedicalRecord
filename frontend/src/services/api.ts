import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export interface User {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  user_type: 'individual' | 'lab';
  created_at: string;
}

export interface TestResult {
  id: number;
  test_name: string;
  value: number;
  unit?: string;
  reference_range?: string;
  status?: string;
  created_at: string;
}

export interface Report {
  id: number;
  user_id: number;
  file_name: string;
  report_date: string;
  uploaded_at: string;
  notes?: string;
  test_results: TestResult[];
}

export interface TrendData {
  test_name: string;
  values: number[];
  dates: string[];
  units?: string;
  reference_range?: string;
  trend_direction?: string;
  percentage_change?: number;
}

export interface TrendResponse {
  trends: TrendData[];
  summary: {
    total_tests: number;
    total_reports: number;
    date_range: {
      start?: string;
      end?: string;
    };
  };
}

export interface GraphData {
  test_name: string;
  labels: string[];
  values: number[];
  reference_min?: number;
  reference_max?: number;
}

export interface Recommendation {
  test_name: string;
  reason: string;
  priority: 'high' | 'medium' | 'low';
  suggested_frequency?: string;
}

export interface RecommendationsResponse {
  recommendations: Recommendation[];
}

// Auth API
export const authAPI = {
  register: async (userData: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    user_type?: 'individual' | 'lab';
  }) => {
    const response = await api.post('/api/auth/register', userData);
    return response.data;
  },

  login: async (username: string, password: string) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    const response = await api.post('/api/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },

  getCurrentUser: (): User | null => {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  },
};

// Reports API
export const reportsAPI = {
  upload: async (file: File, reportDate: string, notes?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('report_date', reportDate);
    if (notes) {
      formData.append('notes', notes);
    }
    const response = await api.post('/api/reports/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getAll: async (): Promise<Report[]> => {
    const response = await api.get('/api/reports');
    return response.data;
  },

  getById: async (id: number): Promise<Report> => {
    const response = await api.get(`/api/reports/${id}`);
    return response.data;
  },

  delete: async (id: number) => {
    const response = await api.delete(`/api/reports/${id}`);
    return response.data;
  },
};

// Analytics API
export const analyticsAPI = {
  getTrends: async (testName?: string): Promise<TrendResponse> => {
    const params = testName ? { test_name: testName } : {};
    const response = await api.get('/api/analytics/trends', { params });
    return response.data;
  },

  getGraph: async (testName: string): Promise<GraphData> => {
    const response = await api.get(`/api/analytics/graphs/${testName}`);
    return response.data;
  },

  getRecommendations: async (): Promise<RecommendationsResponse> => {
    const response = await api.get('/api/analytics/recommendations');
    return response.data;
  },
};

export default api;
