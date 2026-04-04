import type { Message } from '@/types';

interface Props {
  message: Message;
}

export default function ChatMessage({ message }: Props) {
  const isUser = message.role === 'user';

  return (
    <div className={`chat-message ${isUser ? 'chat-message-user' : 'chat-message-assistant'}`}>
      <div className="chat-message-role">{isUser ? '你' : 'AI'}</div>
      <div className="chat-message-content">{message.content}</div>
      {message.emotion && (
        <span className="chat-message-emotion">{message.emotion}</span>
      )}
      <time className="chat-message-time">
        {new Date(message.created_at).toLocaleTimeString()}
      </time>
    </div>
  );
}
