import client from '@/api/client';
import type { DigitalWill, Heir } from '@/types';

export function getWill(): Promise<DigitalWill | null> {
  return client.get('/ethics/will');
}

export function updateWill(
  data: Partial<DigitalWill>,
): Promise<DigitalWill> {
  return client.put('/ethics/will', data);
}

export function listHeirs(): Promise<Heir[]> {
  return client.get('/ethics/heirs');
}

export function addHeir(data: Partial<Heir>): Promise<Heir> {
  return client.post('/ethics/heirs', data);
}

export function removeHeir(id: number): Promise<void> {
  return client.delete(`/ethics/heirs/${id}`);
}
