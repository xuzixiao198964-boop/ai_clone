import client from '@/api/client';
import type { GrowthSnapshot, TimeCapsule } from '@/types';

export function createSnapshot(label: string): Promise<GrowthSnapshot> {
  return client.post('/growth/snapshots', { label });
}

export function listSnapshots(): Promise<GrowthSnapshot[]> {
  return client.get('/growth/snapshots');
}

export function createCapsule(
  data: Partial<TimeCapsule>,
): Promise<TimeCapsule> {
  return client.post('/growth/capsules', data);
}

export function listCapsules(): Promise<TimeCapsule[]> {
  return client.get('/growth/capsules');
}
