import client from '@/api/client';
import type { Memory } from '@/types';

export function createMemory(
  data: Partial<Memory>,
): Promise<Memory> {
  return client.post('/memories', data);
}

export function listMemories(): Promise<Memory[]> {
  return client.get('/memories');
}

export function searchMemories(
  query: string,
  type?: string,
): Promise<Memory[]> {
  return client.get('/memories/search', { params: { query, type } });
}

export function deleteMemory(id: number): Promise<void> {
  return client.delete(`/memories/${id}`);
}
