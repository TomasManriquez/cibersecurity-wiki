import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { 
  User, 
  Document, 
  DocumentCreate, 
  DocumentUpdate, 
  ChatMessage, 
  ChatSession, 
  ChatQuery, 
  ChatResponse, 
  AuthTokens, 
  LoginCredentials,
  ApiResponse,
  PaginatedResponse,
  DashboardStats
} from '../types';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: '/api/v1',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // Request interceptor for auth
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.api.interceptors.response.use(
      (response) => response,
      async (error) => {
        if (error.response?.status === 401) {
          // Try to refresh token
          const refreshToken = localStorage.getItem('refresh_token');
          if (refreshToken) {
            try {
              const response = await this.refreshToken(refreshToken);
              localStorage.setItem('access_token', response.data.access_token);
              localStorage.setItem('refresh_token', response.data.refresh_token);
              
              // Retry original request
              error.config.headers.Authorization = `Bearer ${response.data.access_token}`;
              return this.api(error.config);
            } catch (refreshError) {
              // Clear tokens and redirect to login
              localStorage.removeItem('access_token');
              localStorage.removeItem('refresh_token');
              window.location.href = '/login';
            }
          }
        }
        return Promise.reject(error);
      }
    );
  }

  // Authentication
  async login(credentials: LoginCredentials): Promise<AuthTokens> {
    const response = await this.api.post<ApiResponse<AuthTokens>>('/auth/login', credentials);
    return response.data.data!;
  }

  async logout(): Promise<void> {
    await this.api.post('/auth/logout');
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  async refreshToken(refreshToken: string): Promise<AxiosResponse<ApiResponse<AuthTokens>>> {
    return this.api.post('/auth/refresh', { refresh_token: refreshToken });
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get<ApiResponse<User>>('/auth/me');
    return response.data.data!;
  }

  // Users
  async getUsers(page: number = 1, size: number = 20): Promise<PaginatedResponse<User>> {
    const response = await this.api.get<ApiResponse<PaginatedResponse<User>>>(`/users?page=${page}&size=${size}`);
    return response.data.data!;
  }

  async createUser(userData: Partial<User>): Promise<User> {
    const response = await this.api.post<ApiResponse<User>>('/users', userData);
    return response.data.data!;
  }

  async updateUser(id: number, userData: Partial<User>): Promise<User> {
    const response = await this.api.put<ApiResponse<User>>(`/users/${id}`, userData);
    return response.data.data!;
  }

  async deleteUser(id: number): Promise<void> {
    await this.api.delete(`/users/${id}`);
  }

  // Documents
  async getDocuments(
    page: number = 1, 
    size: number = 20, 
    search?: string, 
    category?: string,
    confidentiality_level?: string
  ): Promise<PaginatedResponse<Document>> {
    const params = new URLSearchParams();
    params.append('page', page.toString());
    params.append('size', size.toString());
    if (search) params.append('search', search);
    if (category) params.append('category', category);
    if (confidentiality_level) params.append('confidentiality_level', confidentiality_level);
    
    const response = await this.api.get<ApiResponse<PaginatedResponse<Document>>>(`/documents?${params}`);
    return response.data.data!;
  }

  async getDocument(id: number): Promise<Document> {
    const response = await this.api.get<ApiResponse<Document>>(`/documents/${id}`);
    return response.data.data!;
  }

  async createDocument(document: DocumentCreate): Promise<Document> {
    const response = await this.api.post<ApiResponse<Document>>('/documents', document);
    return response.data.data!;
  }

  async updateDocument(id: number, document: DocumentUpdate): Promise<Document> {
    const response = await this.api.put<ApiResponse<Document>>(`/documents/${id}`, document);
    return response.data.data!;
  }

  async deleteDocument(id: number): Promise<void> {
    await this.api.delete(`/documents/${id}`);
  }

  async exportDocument(id: number, format: 'pdf' | 'md'): Promise<Blob> {
    const response = await this.api.get(`/documents/${id}/export`, {
      params: { format },
      responseType: 'blob'
    });
    return response.data;
  }

  async uploadAttachment(documentId: number, file: File): Promise<DocumentAttachment> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await this.api.post<ApiResponse<DocumentAttachment>>(`/documents/${documentId}/attachments`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data.data!;
  }

  // Chat
  async getChatSessions(): Promise<ChatSession[]> {
    const response = await this.api.get<ApiResponse<ChatSession[]>>('/chat/sessions');
    return response.data.data!;
  }

  async getChatSession(id: string): Promise<ChatSession> {
    const response = await this.api.get<ApiResponse<ChatSession>>(`/chat/sessions/${id}`);
    return response.data.data!;
  }

  async createChatSession(title?: string): Promise<ChatSession> {
    const response = await this.api.post<ApiResponse<ChatSession>>('/chat/sessions', { title });
    return response.data.data!;
  }

  async sendMessage(query: ChatQuery): Promise<ChatResponse> {
    const response = await this.api.post<ApiResponse<ChatResponse>>('/chat/query', query);
    return response.data.data!;
  }

  async sendMessageStream(query: ChatQuery): Promise<ReadableStream<Uint8Array>> {
    const response = await this.api.post('/chat/query', { ...query, stream: true }, {
      responseType: 'stream'
    });
    return response.data;
  }

  async provideFeedback(messageId: number, feedback: 'positive' | 'negative'): Promise<void> {
    await this.api.post(`/chat/messages/${messageId}/feedback`, { feedback });
  }

  // Dashboard
  async getDashboardStats(): Promise<DashboardStats> {
    const response = await this.api.get<ApiResponse<DashboardStats>>('/dashboard/stats');
    return response.data.data!;
  }

  // Categories
  async getCategories(): Promise<string[]> {
    const response = await this.api.get<ApiResponse<string[]>>('/documents/categories');
    return response.data.data!;
  }
}

export const apiService = new ApiService();