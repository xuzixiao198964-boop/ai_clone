import client from '@/api/client';
import type {
  KnowledgePerson,
  KnowledgeEvent,
  KnowledgePreference,
  KnowledgeOpinion,
} from '@/types';

export function listPersons(): Promise<KnowledgePerson[]> {
  return client.get('/knowledge/persons');
}

export function createPerson(
  data: Partial<KnowledgePerson>,
): Promise<KnowledgePerson> {
  return client.post('/knowledge/persons', data);
}

export function deletePerson(id: number): Promise<void> {
  return client.delete(`/knowledge/persons/${id}`);
}

export function listEvents(): Promise<KnowledgeEvent[]> {
  return client.get('/knowledge/events');
}

export function createEvent(
  data: Partial<KnowledgeEvent>,
): Promise<KnowledgeEvent> {
  return client.post('/knowledge/events', data);
}

export function listPreferences(): Promise<KnowledgePreference[]> {
  return client.get('/knowledge/preferences');
}

export function createPreference(
  data: Partial<KnowledgePreference>,
): Promise<KnowledgePreference> {
  return client.post('/knowledge/preferences', data);
}

export function listOpinions(): Promise<KnowledgeOpinion[]> {
  return client.get('/knowledge/opinions');
}

export function createOpinion(
  data: Partial<KnowledgeOpinion>,
): Promise<KnowledgeOpinion> {
  return client.post('/knowledge/opinions', data);
}
