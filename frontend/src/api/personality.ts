import client from '@/api/client';
import type { PersonalityProfile, PersonalityScene } from '@/types';

export function submitTest(
  answers: Record<string, number>,
): Promise<PersonalityProfile> {
  return client.post('/personality/test', { answers });
}

export function getProfile(): Promise<PersonalityProfile> {
  return client.get('/personality/profile');
}

export function listScenes(): Promise<PersonalityScene[]> {
  return client.get('/personality/scenes');
}
