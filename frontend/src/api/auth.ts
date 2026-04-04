import client from '@/api/client';
import type { User, TokenResponse } from '@/types';

export function register(
  username: string,
  password: string,
  nickname?: string,
): Promise<User> {
  return client.post('/auth/register', { username, password, nickname });
}

export function login(
  username: string,
  password: string,
): Promise<TokenResponse> {
  return client.post('/auth/login', { username, password });
}

export function refreshToken(token: string): Promise<TokenResponse> {
  return client.post('/auth/refresh', { token });
}
