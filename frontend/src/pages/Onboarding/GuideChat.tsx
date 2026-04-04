import { useState, useEffect, useRef } from 'react';
import client from '@/api/client';

interface GuideChatProps {
  module: string;
  onComplete: () => void;
  onSkip: () => void;
}

interface ChatMessage {
  id: string;
  role: 'assistant' | 'user';
  content: string;
}

export default function GuideChat({ module, onComplete, onSkip }: GuideChatProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [userInput, setUserInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [canComplete, setCanComplete] = useState(false);
  const [entriesCount, setEntriesCount] = useState(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    startGuide();
  }, [module]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const startGuide = async () => {
    try {
      const response = await client.post('/api/v1/onboarding-guide/start', {
        module,
      });

      setMessages([
        {
          id: 'start',
          role: 'assistant',
          content: response.data.message,
        },
      ]);
    } catch (error) {
      console.error('Failed to start guide:', error);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!userInput.trim() || loading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: userInput,
    };
    setMessages((prev) => [...prev, userMsg]);
    setUserInput('');
    setLoading(true);

    try {
      const response = await client.post('/api/v1/onboarding-guide/process', {
        module,
        user_input: userInput,
      });

      const aiMsg: ChatMessage = {
        id: `ai-${Date.now()}`,
        role: 'assistant',
        content: response.data.message,
      };
      setMessages((prev) => [...prev, aiMsg]);

      // 更新状态
      setEntriesCount(response.data.entries_count || 0);
      setCanComplete(response.data.status === 'can_complete');
    } catch (error) {
      console.error('Failed to process input:', error);
      const errorMsg: ChatMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: '抱歉，处理你的输入时出现了问题。请重试。',
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async () => {
    try {
      await client.post('/api/v1/onboarding-guide/complete', {
        module,
      });
      onComplete();
    } catch (error) {
      console.error('Failed to complete guide:', error);
      onComplete(); // 即使失败也继续
    }
  };

  return (
    <div className="guide-chat">
      <div className="guide-chat-messages">
        {messages.map((msg) => (
          <div key={msg.id} className={`message message-${msg.role}`}>
            <div className="message-content">{msg.content}</div>
          </div>
        ))}
        {loading && (
          <div className="message message-assistant">
            <div className="message-content">正在思考...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="guide-chat-input">
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            placeholder="输入你的回答..."
            disabled={loading}
          />
          <button type="submit" disabled={loading || !userInput.trim()}>
            发送
          </button>
        </form>
      </div>

      <div className="guide-chat-actions">
        {entriesCount > 0 && (
          <div className="entries-count">已记录 {entriesCount} 条信息</div>
        )}
        <div className="action-buttons">
          <button onClick={onSkip} className="btn-skip">
            跳过此步骤
          </button>
          {canComplete && (
            <button onClick={handleComplete} className="btn-complete">
              完成并继续
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
