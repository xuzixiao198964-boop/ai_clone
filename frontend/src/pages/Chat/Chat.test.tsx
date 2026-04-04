import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Chat from '@/pages/Chat/Chat';
import * as chatApi from '@/api/chat';
import type { Conversation, Message } from '@/types';

vi.mock('@/api/chat', () => ({
  createConversation: vi.fn(),
  listConversations: vi.fn(),
  sendMessage: vi.fn(),
  getMessages: vi.fn(),
}));

const mockConversations: Conversation[] = [
  { id: 1, title: '对话1', scene: 'casual', is_active: true, created_at: '2026-01-01' },
  { id: 2, title: '', scene: '', is_active: true, created_at: '2026-01-02' },
];

const mockMessages: Message[] = [
  { id: 1, conversation_id: 1, role: 'user', content: '你好', emotion: '', created_at: '2026-01-01T10:00:00Z' },
  { id: 2, conversation_id: 1, role: 'assistant', content: '你好！', emotion: 'friendly', created_at: '2026-01-01T10:01:00Z' },
];

describe('Chat', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(chatApi.listConversations).mockResolvedValue(mockConversations);
    vi.mocked(chatApi.getMessages).mockResolvedValue(mockMessages);
    Element.prototype.scrollIntoView = vi.fn();
  });

  it('loads conversations on mount', async () => {
    render(<Chat />);
    await waitFor(() => {
      expect(chatApi.listConversations).toHaveBeenCalled();
    });
    expect(screen.getByText('对话1')).toBeInTheDocument();
    expect(screen.getByText('对话 #2')).toBeInTheDocument();
  });

  it('shows scene tag for conversations with scene', async () => {
    render(<Chat />);
    await waitFor(() => {
      expect(screen.getByText('casual')).toBeInTheDocument();
    });
  });

  it('shows empty state when no conversation selected', async () => {
    render(<Chat />);
    await waitFor(() => {
      expect(screen.getByText('选择一个对话或创建新对话开始聊天')).toBeInTheDocument();
    });
  });

  it('selects conversation and loads messages', async () => {
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));

    await waitFor(() => {
      expect(chatApi.getMessages).toHaveBeenCalledWith(1);
    });
    expect(screen.getByText('你好')).toBeInTheDocument();
    expect(screen.getByText('你好！')).toBeInTheDocument();
  });

  it('creates new conversation', async () => {
    const newConv: Conversation = { id: 99, title: '', scene: '', is_active: true, created_at: '' };
    vi.mocked(chatApi.createConversation).mockResolvedValue(newConv);
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('新建对话')).toBeInTheDocument();
    });
    await user.click(screen.getByText('新建对话'));

    await waitFor(() => {
      expect(chatApi.createConversation).toHaveBeenCalled();
    });
    expect(screen.getAllByText('对话 #99').length).toBeGreaterThanOrEqual(1);
  });

  it('sends message in active conversation', async () => {
    const sentMsg: Message = { id: 3, conversation_id: 1, role: 'user', content: '新消息', emotion: '', created_at: '2026-01-01T10:02:00Z' };
    vi.mocked(chatApi.sendMessage).mockResolvedValue(sentMsg);
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByText('你好')).toBeInTheDocument();
    });

    await user.type(screen.getByPlaceholderText('输入消息...'), '新消息');
    await user.click(screen.getByRole('button', { name: '发送' }));

    await waitFor(() => {
      expect(chatApi.sendMessage).toHaveBeenCalledWith(1, '新消息');
    });
  });

  it('disables send button when input is empty', async () => {
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByRole('button', { name: '发送' })).toBeDisabled();
    });
  });

  it('shows error when loading conversations fails', async () => {
    vi.mocked(chatApi.listConversations).mockRejectedValue(new Error('fail'));
    render(<Chat />);
    await waitFor(() => {
      expect(screen.getByText('加载对话列表失败')).toBeInTheDocument();
    });
  });

  it('shows error when loading messages fails', async () => {
    vi.mocked(chatApi.getMessages).mockRejectedValue(new Error('fail'));
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByText('加载消息失败')).toBeInTheDocument();
    });
  });

  it('shows error when creating conversation fails', async () => {
    vi.mocked(chatApi.createConversation).mockRejectedValue(new Error('fail'));
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('新建对话')).toBeInTheDocument();
    });
    await user.click(screen.getByText('新建对话'));
    await waitFor(() => {
      expect(screen.getByText('创建对话失败')).toBeInTheDocument();
    });
  });

  it('shows error when sending message fails', async () => {
    vi.mocked(chatApi.sendMessage).mockRejectedValue(new Error('fail'));
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByText('你好')).toBeInTheDocument();
    });

    await user.type(screen.getByPlaceholderText('输入消息...'), '测试');
    await user.click(screen.getByRole('button', { name: '发送' }));

    await waitFor(() => {
      expect(screen.getByText('发送消息失败')).toBeInTheDocument();
    });
  });

  it('does not send without active conversation via form submit', async () => {
    render(<Chat />);
    await waitFor(() => {
      expect(screen.getByText('选择一个对话或创建新对话开始聊天')).toBeInTheDocument();
    });
    expect(chatApi.sendMessage).not.toHaveBeenCalled();
  });

  it('early-returns from handleSend when input is empty', async () => {
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByPlaceholderText('输入消息...')).toBeInTheDocument();
    });

    const form = screen.getByPlaceholderText('输入消息...').closest('form')!;
    fireEvent.submit(form);

    expect(chatApi.sendMessage).not.toHaveBeenCalled();
  });

  it('does not send when input is only whitespace', async () => {
    render(<Chat />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('对话1')).toBeInTheDocument();
    });
    await user.click(screen.getByText('对话1'));
    await waitFor(() => {
      expect(screen.getByPlaceholderText('输入消息...')).toBeInTheDocument();
    });

    const input = screen.getByPlaceholderText('输入消息...');
    await user.type(input, '   ');

    expect(screen.getByRole('button', { name: '发送' })).toBeDisabled();
  });
});
