import client from '@/api/client';
import {
  listPersons,
  createPerson,
  deletePerson,
  listEvents,
  createEvent,
  listPreferences,
  createPreference,
  listOpinions,
  createOpinion,
} from '@/api/knowledge';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('knowledge API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('listPersons', () => {
    it('gets /knowledge/persons', async () => {
      const list = [{ id: 1, name: 'Alice' }];
      vi.mocked(client.get).mockResolvedValue(list);
      const result = await listPersons();
      expect(client.get).toHaveBeenCalledWith('/knowledge/persons');
      expect(result).toEqual(list);
    });
  });

  describe('createPerson', () => {
    it('posts to /knowledge/persons', async () => {
      const data = { name: 'Bob', relation_type: 'friend' };
      const created = { id: 2, ...data, closeness: 5, description: '' };
      vi.mocked(client.post).mockResolvedValue(created);
      const result = await createPerson(data);
      expect(client.post).toHaveBeenCalledWith('/knowledge/persons', data);
      expect(result).toEqual(created);
    });
  });

  describe('deletePerson', () => {
    it('deletes /knowledge/persons/:id', async () => {
      vi.mocked(client.delete).mockResolvedValue(undefined);
      await deletePerson(3);
      expect(client.delete).toHaveBeenCalledWith('/knowledge/persons/3');
    });
  });

  describe('listEvents', () => {
    it('gets /knowledge/events', async () => {
      const list = [{ id: 1, title: 'Birthday' }];
      vi.mocked(client.get).mockResolvedValue(list);
      const result = await listEvents();
      expect(client.get).toHaveBeenCalledWith('/knowledge/events');
      expect(result).toEqual(list);
    });
  });

  describe('createEvent', () => {
    it('posts to /knowledge/events', async () => {
      const data = { title: 'Party', event_date: '2026-01-01' };
      vi.mocked(client.post).mockResolvedValue({ id: 1, ...data });
      const result = await createEvent(data);
      expect(client.post).toHaveBeenCalledWith('/knowledge/events', data);
      expect(result).toEqual({ id: 1, ...data });
    });
  });

  describe('listPreferences', () => {
    it('gets /knowledge/preferences', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      const result = await listPreferences();
      expect(client.get).toHaveBeenCalledWith('/knowledge/preferences');
      expect(result).toEqual([]);
    });
  });

  describe('createPreference', () => {
    it('posts to /knowledge/preferences', async () => {
      const data = { category: 'food', item: 'pizza', attitude: 'like', reason: 'tasty' };
      vi.mocked(client.post).mockResolvedValue({ id: 1, ...data });
      const result = await createPreference(data);
      expect(client.post).toHaveBeenCalledWith('/knowledge/preferences', data);
      expect(result).toEqual({ id: 1, ...data });
    });
  });

  describe('listOpinions', () => {
    it('gets /knowledge/opinions', async () => {
      vi.mocked(client.get).mockResolvedValue([]);
      const result = await listOpinions();
      expect(client.get).toHaveBeenCalledWith('/knowledge/opinions');
      expect(result).toEqual([]);
    });
  });

  describe('createOpinion', () => {
    it('posts to /knowledge/opinions', async () => {
      const data = { topic: 'AI', domain: 'tech', stance: 'positive', arguments: ['useful'] };
      vi.mocked(client.post).mockResolvedValue({ id: 1, ...data, sensitivity: 3 });
      const result = await createOpinion(data);
      expect(client.post).toHaveBeenCalledWith('/knowledge/opinions', data);
      expect(result).toEqual({ id: 1, ...data, sensitivity: 3 });
    });
  });
});
