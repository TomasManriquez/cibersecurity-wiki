export interface User {
  id: number;
  username: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  last_login: string | null;
}

export enum UserRole {
  ADMIN = 'admin',
  USER_SEREMI = 'user_seremi',
  USER_READER = 'user_reader'
}

export interface Document {
  id: number;
  title: string;
  content: string;
  category: string;
  tags: string[];
  confidentiality_level: ConfidentialityLevel;
  author_id: number;
  author: User;
  created_at: string;
  updated_at: string;
  version: number;
  is_public: boolean;
  attachments: DocumentAttachment[];
}

export enum ConfidentialityLevel {
  PUBLIC = 'public',
  INTERNAL = 'internal',
  CONFIDENTIAL = 'confidential',
  RESTRICTED = 'restricted'
}

export interface DocumentAttachment {
  id: number;
  filename: string;
  file_path: string;
  file_size: number;
  mime_type: string;
  uploaded_by_id: number;
  uploaded_by: User;
  uploaded_at: string;
}

export interface DocumentCreate {
  title: string;
  content: string;
  category: string;
  tags: string[];
  confidentiality_level: ConfidentialityLevel;
  is_public: boolean;
}

export interface DocumentUpdate {
  title?: string;
  content?: string;
  category?: string;
  tags?: string[];
  confidentiality_level?: ConfidentialityLevel;
  is_public?: boolean;
}

export interface ChatMessage {
  id: number;
  session_id: string;
  user_id: number;
  message_type: 'user' | 'assistant';
  content: string;
  timestamp: string;
  feedback?: 'positive' | 'negative';
}

export interface ChatSession {
  id: string;
  user_id: number;
  title: string;
  created_at: string;
  updated_at: string;
  messages: ChatMessage[];
}

export interface ChatQuery {
  query: string;
  session_id?: string;
  stream?: boolean;
}

export interface ChatResponse {
  response: string;
  session_id: string;
  sources?: Document[];
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  errors?: string[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface DashboardStats {
  total_documents: number;
  total_users: number;
  recent_documents: Document[];
  recent_chats: ChatSession[];
}

export const isEditor = (role: UserRole): boolean => {
  return role === UserRole.ADMIN || role === UserRole.USER_SEREMI;
}

export const isAdmin = (role: UserRole): boolean => {
  return role === UserRole.ADMIN;
}

export const isReader = (role : UserRole): boolean => {
  return role === UserRole.USER_READER;
}