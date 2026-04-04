import { useState, useEffect, useRef } from 'react';
import * as chatApi from '@/api/chat';
import ChatMessage from '@/components/ChatMessage/ChatMessage';
import type { Conversation, Message } from '@/types';

export default function Chat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConv, setActiveConv] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadConversations();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadConversations = async () => {
    try {
      const list = await chatApi.listConversations();
      setConversations(list);
    } catch {
      setError('加载对话列表失败');
    }
  };

  const selectConversation = async (conv: Conversation) => {
    setActiveConv(conv);
    setError('');
    try {
      const msgs = await chatApi.getMessages(conv.id);
      setMessages(msgs);
    } catch {
      setError('加载消息失败');
    }
  };

  const handleNewConversation = async () => {
    try {
      const conv = await chatApi.createConversation();
      setConversations((prev) => [conv, ...prev]);
      setActiveConv(conv);
      setMessages([]);
    } catch {
      setError('创建对话失败');
    }
  };

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    /* v8 ignore next -- activeConv is always truthy when form is rendered */
    if (!activeConv) return;
    const content = input.trim();
    setInput('');
    setLoading(true);
    setError('');
    try {
      const msg = await chatApi.sendMessage(activeConv.id, content);
      setMessages((prev) => [...prev, msg]);
    } catch {
      setError('发送消息失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-page">
      <aside className="chat-sidebar">
        <button className="btn btn-primary btn-block" onClick={handleNewConversation}>
          新建对话
        </button>
        <ul className="conversation-list">
          {conversations.map((conv) => (
            <li
              key={conv.id}
              className={`conversation-item${activeConv?.id === conv.id ? ' active' : ''}`}
              onClick={() => selectConversation(conv)}
            >
              <span>{conv.title || `对话 #${conv.id}`}</span>
              {conv.scene && <small>{conv.scene}</small>}
            </li>
          ))}
        </ul>
      </aside>

      <section className="chat-main">
        {error && <div className="error-message">{error}</div>}
        {activeConv ? (
          <>
            <header className="chat-header">
              <h2>{activeConv.title || `对话 #${activeConv.id}`}</h2>
            </header>
            <div className="chat-messages">
              {messages.map((msg) => (
                <ChatMessage key={msg.id} message={msg} />
              ))}
              <div ref={messagesEndRef} />
            </div>
            <form className="chat-input-form" onSubmit={handleSend}>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="输入消息..."
                disabled={loading}
              />
              <button className="btn btn-primary" type="submit" disabled={loading || !input.trim()}>
                {loading ? '发送中...' : '发送'}
              </button>
            </form>
          </>
        ) : (
          <div className="chat-empty">
            <p>选择一个对话或创建新对话开始聊天</p>
          </div>
        )}
      </section>
    </div>
  );
}
