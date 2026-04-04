import client from '@/api/client';
import type { Conversation, Message } from '@/types';

export function createConversation(
  title?: string,
  scene?: string,
): Promise<Conversation> {
  return client.post('/conversations', { title, scene });
}

export function listConversations(): Promise<Conversation[]> {
  return client.get('/conversations');
}

export function sendMessage(
  conversationId: number,
  content: string,
): Promise<Message> {
  return client.post(`/conversations/${conversationId}/messages`, { content });
}

export function getMessages(conversationId: number): Promise<Message[]> {
  return client.get(`/conversations/${conversationId}/messages`);
}
