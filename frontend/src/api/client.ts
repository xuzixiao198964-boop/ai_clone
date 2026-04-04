import axios from 'axios';
import { getToken, setToken, setRefreshToken, removeToken, removeRefreshToken, getRefreshToken } from '@/utils/storage';
import type { ApiResponse, TokenResponse } from '@/types';

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

client.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let pendingRequests: Array<(token: string) => void> = [];

client.interceptors.response.use(
  (response) => {
    const apiResp = response.data as ApiResponse<unknown>;
    return apiResp.data as never;
  },
  async (error) => {
    const originalRequest = error.config;
    const isAuthRequest = originalRequest?.url?.includes('/auth/');

    if (error.response?.status === 401 && !originalRequest._retry && !isAuthRequest) {
      const refreshTokenValue = getRefreshToken();
      if (!refreshTokenValue) {
        removeToken();
        removeRefreshToken();
        window.location.href = '/app/login';
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve) => {
          pendingRequests.push((token: string) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            resolve(client(originalRequest));
          });
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const resp = await axios.post<ApiResponse<TokenResponse>>(
          '/api/v1/auth/refresh',
          { token: refreshTokenValue },
        );
        const tokens = resp.data.data!;
        setToken(tokens.access_token);
        setRefreshToken(tokens.refresh_token);

        pendingRequests.forEach((cb) => cb(tokens.access_token));
        pendingRequests = [];

        originalRequest.headers.Authorization = `Bearer ${tokens.access_token}`;
        return client(originalRequest);
      } catch {
        removeToken();
        removeRefreshToken();
        window.location.href = '/app/login';
        return Promise.reject(error);
      /* v8 ignore next 3 -- finally always runs; V8 phantom branch */
      } finally {
        isRefreshing = false;
      }
    }

    const apiMessage = error.response?.data?.message;
    if (apiMessage) {
      return Promise.reject(new Error(apiMessage));
    }
    return Promise.reject(error);
  },
);

export default client;
