import { render, screen } from '@testing-library/react';
import ChatMessage from '@/components/ChatMessage/ChatMessage';
import type { Message } from '@/types';

describe('ChatMessage', () => {
  const baseMessage: Message = {
    id: 1,
    conversation_id: 1,
    role: 'user',
    content: 'Hello world',
    emotion: '',
    created_at: '2026-04-01T10:30:00Z',
  };

  it('renders user message with correct role label', () => {
    render(<ChatMessage message={baseMessage} />);
    expect(screen.getByText('你')).toBeInTheDocument();
    expect(screen.getByText('Hello world')).toBeInTheDocument();
  });

  it('applies user message CSS class', () => {
    const { container } = render(<ChatMessage message={baseMessage} />);
    expect(container.querySelector('.chat-message-user')).toBeInTheDocument();
  });

  it('renders assistant message with correct role label', () => {
    const msg: Message = { ...baseMessage, role: 'assistant' };
    render(<ChatMessage message={msg} />);
    expect(screen.getByText('AI')).toBeInTheDocument();
  });

  it('applies assistant message CSS class', () => {
    const msg: Message = { ...baseMessage, role: 'assistant' };
    const { container } = render(<ChatMessage message={msg} />);
    expect(container.querySelector('.chat-message-assistant')).toBeInTheDocument();
  });

  it('shows emotion badge when emotion is present', () => {
    const msg: Message = { ...baseMessage, emotion: 'happy' };
    render(<ChatMessage message={msg} />);
    expect(screen.getByText('happy')).toBeInTheDocument();
  });

  it('does not show emotion badge when emotion is empty', () => {
    render(<ChatMessage message={baseMessage} />);
    const { container } = render(<ChatMessage message={baseMessage} />);
    expect(container.querySelector('.chat-message-emotion')).not.toBeInTheDocument();
  });

  it('displays formatted time', () => {
    render(<ChatMessage message={baseMessage} />);
    const time = screen.getByRole('time');
    expect(time).toBeInTheDocument();
    expect(time.textContent).toBeTruthy();
  });
});
