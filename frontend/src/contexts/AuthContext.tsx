import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import api from '../api';

export interface UserProfile {
  bio?: string;
  niche?: string;
  platform?: string;
  followers?: number;
  engagement_rate?: number;
  rates?: string;
  company_name?: string;
  industry?: string;
  budget?: number;
  website?: string;
}

export interface User {
  id: number;
  email: string;
  name: string;
  role: 'influencer' | 'company' | 'admin';
  profile?: UserProfile;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name: string, role: string) => Promise<void>;
  logout: () => void;
  updateUser: (user: User) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchUser = useCallback(async () => {
    const token = localStorage.getItem('influenza_token');
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const response = await api.get('/api/auth/me');
      setUser(response.data);
    } catch {
      localStorage.removeItem('influenza_token');
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  const login = async (email: string, password: string) => {
    const response = await api.post('/api/auth/login', { email, password });
    const { access_token } = response.data;
    localStorage.setItem('influenza_token', access_token);
    // Fetch full user data including profile
    const meResponse = await api.get('/api/auth/me');
    setUser(meResponse.data);
  };

  const register = async (email: string, password: string, name: string, role: string) => {
    const response = await api.post('/api/auth/register', { email, password, name, role });
    const { access_token } = response.data;
    localStorage.setItem('influenza_token', access_token);
    // Fetch full user data including profile
    const meResponse = await api.get('/api/auth/me');
    setUser(meResponse.data);
  };

  const logout = () => {
    localStorage.removeItem('influenza_token');
    setUser(null);
  };

  const updateUser = (updatedUser: User) => {
    setUser(updatedUser);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        loading,
        login,
        register,
        logout,
        updateUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export default AuthContext;
