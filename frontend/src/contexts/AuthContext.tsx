import React, { createContext, useContext, useState, useEffect } from 'react';
import { User, AuthState } from '../types';
import { ApiService } from '../services/api';

interface AuthContextType extends AuthState {
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (roleName: string) => boolean;
  hasPermission: (permCode: string) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [state, setState] = useState<AuthState>({
    user: null,
    token: localStorage.getItem('jml_token'),
    sessionId: localStorage.getItem('jml_session_id'),
    isAuthenticated: !!localStorage.getItem('jml_token'),
    isLoading: true
  });

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('jml_token');
      if (token) {
        try {
          const user = await ApiService.getMe();
          setState({
            user,
            token,
            sessionId: localStorage.getItem('jml_session_id'),
            isAuthenticated: true,
            isLoading: false
          });
        } catch {
          localStorage.removeItem('jml_token');
          localStorage.removeItem('jml_session_id');
          setState({
            user: null,
            token: null,
            sessionId: null,
            isAuthenticated: false,
            isLoading: false
          });
        }
      } else {
        setState(prev => ({ ...prev, isLoading: false }));
      }
    };
    initAuth();
  }, []);

  const login = async (username: string, password: string) => {
    const data = await ApiService.login(username, password);
    localStorage.setItem('jml_token', data.access_token);
    localStorage.setItem('jml_session_id', `sess_${data.user_id.slice(0, 8)}_${Date.now()}`);
    
    // Fetch user profile
    const user = await ApiService.getMe();
    setState({
      user,
      token: data.access_token,
      sessionId: localStorage.getItem('jml_session_id'),
      isAuthenticated: true,
      isLoading: false
    });
  };

  const logout = async () => {
    await ApiService.logout();
    setState({
      user: null,
      token: null,
      sessionId: null,
      isAuthenticated: false,
      isLoading: false
    });
  };

  const hasRole = (roleName: string): boolean => {
    if (!state.user) return false;
    if (state.user.is_superuser) return true;
    return state.user.roles.some(r => r.name.toLowerCase() === roleName.toLowerCase());
  };

  const hasPermission = (permCode: string): boolean => {
    if (!state.user) return false;
    if (state.user.is_superuser) return true;
    const userPerms = state.user.permissions || [];
    return userPerms.includes('*') || userPerms.includes(permCode);
  };

  return (
    <AuthContext.Provider value={{ ...state, login, logout, hasRole, hasPermission }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

