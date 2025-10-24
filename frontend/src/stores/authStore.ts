import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { User, UserRole, LoginCredentials, AuthTokens } from '../types';
import { apiService } from '../services/api';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  tokens: AuthTokens | null;
  
  // Actions
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  setLoading: (loading: boolean) => void;
  clearAuth: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      tokens: null,

      login: async (credentials: LoginCredentials) => {
        set({ isLoading: true });
        try {
          const tokens = await apiService.login(credentials);
          localStorage.setItem('access_token', tokens.access_token);
          localStorage.setItem('refresh_token', tokens.refresh_token);
          
          // Get user details
          const user = await apiService.getCurrentUser();
          
          set({
            user,
            tokens,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error) {
          set({ isLoading: false });
          throw error;
        }
      },

      logout: async () => {
        try {
          await apiService.logout();
        } catch (error) {
          // Log error but continue with logout
          console.error('Logout API error:', error);
        } finally {
          // Clear local storage and state
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          set({
            user: null,
            tokens: null,
            isAuthenticated: false,
            isLoading: false,
          });
        }
      },

      refreshUser: async () => {
        try {
          const user = await apiService.getCurrentUser();
          set({ user, isAuthenticated: true });
        } catch (error) {
          // If we can't refresh user, logout
          get().clearAuth();
        }
      },

      setLoading: (loading: boolean) => {
        set({ isLoading: loading });
      },

      clearAuth: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        set({
          user: null,
          tokens: null,
          isAuthenticated: false,
          isLoading: false,
        });
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        tokens: state.tokens,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

// Utility functions
export const hasRole = (user: User | null, roles: UserRole[]): boolean => {
  if (!user) return false;
  return roles.includes(user.role);
};

export const isAdmin = (user: User | null): boolean => {
  return hasRole(user, [UserRole.ADMIN]);
};

export const isEditor = (user: User | null): boolean => {
  return hasRole(user, [UserRole.ADMIN, UserRole.USER_SEREMI]);
};

export const isReader = (user: User | null): boolean => {
  return hasRole(user, [UserRole.ADMIN, UserRole.USER_SEREMI, UserRole.USER_READER]);
};