import client from '@/api/client';
import {
  createConversation,
  listConversations,
  sendMessage,
  getMessages,
} from '@/api/chat';

vi.mock('@/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

describe('chat API', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('createConversation', () => {
    it('posts to /conversations with title and scene', async () => {
      const conv = { id: 1, title: 'Hello', scene: 'casual', is_active: true, created_at: '' };
      vi.mocked(client.post).mockResolvedValue(conv);

      const result = await createConversation('Hello', 'casual');
      expect(client.post).toHaveBeenCalledWith('/conversations', { title: 'Hello', scene: 'casual' });
      expect(result).toEqual(conv);
    });

    it('posts with undefined title/scene when omitted', async () => {
      vi.mocked(client.post).mockResolvedValue({});
      await createConversation();
      expect(client.post).toHaveBeenCalledWith('/conversations', { title: undefined, scene: undefined });
    });
  });

  describe('listConversations', () => {
    it('gets /conversations', async () => {
      const list = [{ id: 1 }, { id: 2 }];
      vi.mocked(client.get).mockResolvedValue(list);

      const result = await listConversations();
      expect(client.get).toHaveBeenCalledWith('/conversations');
      expect(result).toEqual(list);
    });
  });

  describe('sendMessage', () => {
    it('posts to /conversations/:id/messages with content', async () => {
      const msg = { id: 1, conversation_id: 5, role: 'user', content: 'hi', emotion: '', created_at: '' };
      vi.mocked(client.post).mockResolvedValue(msg);

      const result = await sendMessage(5, 'hi');
      expect(client.post).toHaveBeenCalledWith('/conversations/5/messages', { content: 'hi' });
      expect(result).toEqual(msg);
    });
  });

  describe('getMessages', () => {
    it('gets /conversations/:id/messages', async () => {
      const msgs = [{ id: 1 }, { id: 2 }];
      vi.mocked(client.get).mockResolvedValue(msgs);

      const result = await getMessages(3);
      expect(client.get).toHaveBeenCalledWith('/conversations/3/messages');
      expect(result).toEqual(msgs);
    });
  });
});
