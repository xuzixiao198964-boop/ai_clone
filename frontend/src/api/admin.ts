import client from '@/api/client';
import type { User, AuditLog, SystemConfig } from '@/types';

export function listUsers(skip?: number, limit?: number): Promise<User[]> {
  return client.get('/admin/users', { params: { skip, limit } });
}

export function toggleUserStatus(
  userId: number,
  status: string,
): Promise<User> {
  return client.put(`/admin/users/${userId}/status`, { status });
}

export function getSettings(category?: string): Promise<SystemConfig[]> {
  return client.get('/admin/settings', { params: category ? { category } : {} });
}

export function updateSettings(items: Array<{ key: string; value: string }>): Promise<SystemConfig[]> {
  return client.put('/admin/settings', { items });
}

export function listAuditLogs(
  skip?: number,
  limit?: number,
): Promise<AuditLog[]> {
  return client.get('/admin/audit-logs', { params: { skip, limit } });
}
