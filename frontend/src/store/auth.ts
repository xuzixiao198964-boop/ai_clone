import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from 'react';
import { createElement } from 'react';
import * as authApi from '@/api/auth';
import * as userApi from '@/api/user';
import {
  getToken,
  setToken,
  removeToken,
  setRefreshToken,
  removeRefreshToken,
} from '@/utils/storage';
import type { User } from '@/types';

interface AuthContextValue {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<User>;
  logout: () => void;
  register: (username: string, password: string, nickname?: string) => Promise<User>;
  loadUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setTokenState] = useState<string | null>(getToken());

  const loadUser = useCallback(async () => {
    try {
      const profile = await userApi.getProfile();
      setUser(profile);
    } catch {
      removeToken();
      removeRefreshToken();
      setTokenState(null);
      setUser(null);
    }
  }, []);

  const login = useCallback(async (username: string, password: string): Promise<User> => {
    const resp = await authApi.login(username, password);
    setToken(resp.access_token);
    setRefreshToken(resp.refresh_token);
    setTokenState(resp.access_token);
    const profile = await userApi.getProfile();
    setUser(profile);
    return profile;
  }, []);

  const register = useCallback(
    async (username: string, password: string, nickname?: string): Promise<User> => {
      await authApi.register(username, password, nickname);
      return await login(username, password);
    },
    [login],
  );

  const logout = useCallback(() => {
    removeToken();
    removeRefreshToken();
    setTokenState(null);
    setUser(null);
  }, []);

  useEffect(() => {
    if (token) {
      loadUser();
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const value: AuthContextValue = {
    user,
    token,
    isAuthenticated: !!token && !!user,
    login,
    logout,
    register,
    loadUser,
  };

  return createElement(AuthContext.Provider, { value }, children);
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return ctx;
}
