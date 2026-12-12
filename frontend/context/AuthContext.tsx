'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { getBackendHost } from '../utils/apiHost';

export interface UserSession {
  id: string;
  email: string;
  full_name: string;
  role: 'CEO' | 'ADMIN' | 'EMPLOYEE';
  is_superuser: boolean;
}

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
  const [user, setUser] = useState<UserSession | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    const checkSession = async () => {
      try {
        // Check system setup status
        const setupRes = await fetch(`${getBackendHost()}/api/v1/auth/setup-status`);

        if (setupRes.ok) {
          const setupData = await setupRes.json();
          if (!setupData.initialized && pathname !== '/setup') {
            router.push('/setup');
            setIsLoading(false);
            return;
          }
        }
      } catch {
        // Fallback gracefully
      }

      try {
        const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
        const storedUser = localStorage.getItem('ammos_user') || sessionStorage.getItem('ammos_user');

        if (storedToken && storedUser) {
          setToken(storedToken);
          setUser(JSON.parse(storedUser));
        } else {
          setToken(null);
          setUser(null);
        }
      } catch (e) {
        console.error('Session check error:', e);
      } finally {
        setIsLoading(false);
      }
    };

    checkSession();
  }, [pathname, router]);

  // Protection Guard Effect
  useEffect(() => {
    if (!isLoading) {
      if (!user && pathname !== '/login' && pathname !== '/setup') {
        router.push('/login');
      }
    }
  }, [user, isLoading, pathname, router]);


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
    setUser(null);
    setToken(null);
    localStorage.removeItem('ammos_auth_token');
    localStorage.removeItem('ammos_user');
    sessionStorage.removeItem('ammos_auth_token');
    sessionStorage.removeItem('ammos_user');
    router.push('/login');
  };

  const verifyCEOPin = async (pin: string): Promise<boolean> => {
    try {
      const res = await fetch(`${getBackendHost()}/api/v1/auth/verify-pin`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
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
        isAuthenticated: !!user,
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
