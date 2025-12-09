import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Clear token and redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface Document {
  id: string;
  filename: string;
  text_content: string;
  uploaded_by: string;
  uploaded_at: string;
}

export interface DocumentListResponse {
  documents: Document[];
}

export interface QuestionRequest {
  document_id: string;
  question: string;
}

export interface AnswerResponse {
  answer: string;
}

export interface User {
  username: string;
  role: string;
}

// API functions
export const login = async (username: string, password: string): Promise<TokenResponse> => {
  const response = await api.post<TokenResponse>('/login', { username, password });
  return response.data;
};

export const uploadDocument = async (file: File): Promise<{ document_id: string; filename: string }> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post<{ document_id: string; filename: string }>('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getDocuments = async (): Promise<Document[]> => {
  const response = await api.get<DocumentListResponse>('/documents');
  return response.data.documents;
};

export const getDocument = async (documentId: string): Promise<Document> => {
  const response = await api.get<Document>(`/documents/${documentId}`);
  return response.data;
};

export const askQuestion = async (documentId: string, question: string): Promise<string> => {
  const response = await api.post<AnswerResponse>('/ask', {
    document_id: documentId,
    question,
  });
  return response.data.answer;
};

export default api;

