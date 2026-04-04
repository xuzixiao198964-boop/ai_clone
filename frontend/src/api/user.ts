import client from '@/api/client';
import type { User } from '@/types';

export function getProfile(): Promise<User> {
  return client.get('/users/me');
}

export function updateProfile(
  data: Partial<Pick<User, 'nickname' | 'email' | 'avatar'>>,
): Promise<User> {
  return client.put('/users/me', data);
}

export function changePassword(
  oldPassword: string,
  newPassword: string,
): Promise<void> {
  return client.put('/users/me/password', {
    old_password: oldPassword,
    new_password: newPassword,
  });
}

export function completeOnboarding(): Promise<void> {
  return client.put('/users/me/onboarding');
}
