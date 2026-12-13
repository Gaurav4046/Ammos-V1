'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { getBackendHost } from '../utils/apiHost';

export interface UserSession {
  id: string;
  email: string;
  full_name: string;
  role: 'CEO' | 'ADMIN' | 'EMPLOYEE' | 'DEMO_ACCESS';
  is_superuser: boolean;
}

const DEFAULT_WORKSPACE_USER: UserSession = {
  id: 'demo-viewer',
  email: 'demo@ammos.local',
  full_name: 'AMMOS Demo',
  role: 'DEMO_ACCESS',
  is_superuser: false,
};

interface AuthContextType {
  user: UserSession | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string, rememberMe?: boolean) => Promise<boolean>;
  logout: () => void;
  verifyCEOPin: (pin: string) => Promise<boolean>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserSession | null>(DEFAULT_WORKSPACE_USER);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const router = useRouter();

  useEffect(() => {
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const storedUser = localStorage.getItem('ammos_user') || sessionStorage.getItem('ammos_user');

      if (storedToken && storedUser) {
        setToken(storedToken);
        setUser(JSON.parse(storedUser));
      } else {
        setToken(null);
        setUser(DEFAULT_WORKSPACE_USER);
      }
    } catch (e) {
      console.error('Session restore warning:', e);
      setUser(DEFAULT_WORKSPACE_USER);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const login = async (email: string, password: string, rememberMe: boolean = false): Promise<boolean> => {
    try {
      const res = await fetch(`${getBackendHost()}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, remember_me: rememberMe }),
      });

      if (res.ok) {
        const data = await res.json();
        const userObj = data.user;
        const accessToken = data.access_token;

        setUser(userObj);
        setToken(accessToken);

        localStorage.setItem('ammos_auth_token', accessToken);
        localStorage.setItem('ammos_user', JSON.stringify(userObj));
        sessionStorage.setItem('ammos_auth_token', accessToken);
        sessionStorage.setItem('ammos_user', JSON.stringify(userObj));

        router.push('/dashboard');
        return true;
      }
      return false;
    } catch {
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('ammos_auth_token');
    localStorage.removeItem('ammos_user');
    sessionStorage.removeItem('ammos_auth_token');
    sessionStorage.removeItem('ammos_user');
    setToken(null);
    setUser(DEFAULT_WORKSPACE_USER);
    router.push('/dashboard');
  };

  const verifyCEOPin = async (pin: string): Promise<boolean> => {
    try {
      const headers: Record<string, string> = { 'Content-Type': 'application/json' };
      const activeToken =
        token ||
        (typeof window !== 'undefined'
          ? localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token')
          : null);
      if (activeToken) {
        headers.Authorization = `Bearer ${activeToken}`;
      }
      const res = await fetch(`${getBackendHost()}/api/v1/auth/verify-pin`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ pin_or_password: pin }),
      });

      return res.ok;
    } catch {
      return false;
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: true,
        isLoading,
        login,
        logout,
        verifyCEOPin,
      }}
    >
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
