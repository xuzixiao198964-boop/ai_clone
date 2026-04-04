import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Knowledge from '@/pages/Knowledge/Knowledge';
import * as knowledgeApi from '@/api/knowledge';

vi.mock('@/api/knowledge', () => ({
  listPersons: vi.fn(),
  createPerson: vi.fn(),
  deletePerson: vi.fn(),
  listEvents: vi.fn(),
  createEvent: vi.fn(),
  listPreferences: vi.fn(),
  createPreference: vi.fn(),
  listOpinions: vi.fn(),
  createOpinion: vi.fn(),
}));

describe('Knowledge', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(knowledgeApi.listPersons).mockResolvedValue([
      { id: 1, name: 'Alice', relation_type: '朋友', closeness: 8, description: '' },
    ]);
    vi.mocked(knowledgeApi.listEvents).mockResolvedValue([
      { id: 1, title: '生日', event_date: '2026-03-01', category: '个人', description: '', significance: 9 },
    ]);
    vi.mocked(knowledgeApi.listPreferences).mockResolvedValue([
      { id: 1, category: '食物', item: '比萨', attitude: '喜欢', reason: '好吃' },
    ]);
    vi.mocked(knowledgeApi.listOpinions).mockResolvedValue([
      { id: 1, topic: 'AI', domain: '科技', stance: '支持', arguments: ['有用'], sensitivity: 3 },
    ]);
  });

  it('shows tabs and loads persons by default', async () => {
    render(<Knowledge />);
    expect(screen.getByText('人物')).toBeInTheDocument();
    expect(screen.getByText('事件')).toBeInTheDocument();
    expect(screen.getByText('偏好')).toBeInTheDocument();
    expect(screen.getByText('观点')).toBeInTheDocument();

    await waitFor(() => {
      expect(knowledgeApi.listPersons).toHaveBeenCalled();
    });
    expect(screen.getByText('Alice')).toBeInTheDocument();
  });

  it('switches to events tab', async () => {
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('事件'));
    await waitFor(() => {
      expect(knowledgeApi.listEvents).toHaveBeenCalled();
    });
    expect(screen.getByText('生日')).toBeInTheDocument();
  });

  it('switches to preferences tab', async () => {
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('偏好'));
    await waitFor(() => {
      expect(knowledgeApi.listPreferences).toHaveBeenCalled();
    });
    expect(screen.getByText('比萨')).toBeInTheDocument();
  });

  it('switches to opinions tab', async () => {
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('观点'));
    await waitFor(() => {
      expect(knowledgeApi.listOpinions).toHaveBeenCalled();
    });
    expect(screen.getByText('AI')).toBeInTheDocument();
  });

  it('creates a person with all fields', async () => {
    vi.mocked(knowledgeApi.createPerson).mockResolvedValue({
      id: 2, name: 'Bob', relation_type: '同事', closeness: 7, description: '好同事',
    });
    render(<Knowledge />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('姓名')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('姓名'), 'Bob');
    await user.type(screen.getByLabelText('关系'), '同事');
    fireEvent.change(screen.getByLabelText(/亲密度/), { target: { value: '7' } });
    await user.type(screen.getByLabelText('描述'), '好同事');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(knowledgeApi.createPerson).toHaveBeenCalled();
    });
  });

  it('deletes a person', async () => {
    vi.mocked(knowledgeApi.deletePerson).mockResolvedValue(undefined);
    render(<Knowledge />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '删除' }));

    await waitFor(() => {
      expect(knowledgeApi.deletePerson).toHaveBeenCalledWith(1);
    });
  });

  it('creates an event with all fields', async () => {
    vi.mocked(knowledgeApi.createEvent).mockResolvedValue({
      id: 2, title: '旅行', event_date: '2026-06-01', category: '休闲', description: '去海边', significance: 7,
    });
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('事件'));
    await waitFor(() => {
      expect(screen.getByLabelText('标题')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('标题'), '旅行');
    await user.type(screen.getByLabelText('日期'), '2026-06-01');
    await user.type(screen.getByLabelText('类别'), '休闲');
    await user.type(screen.getByLabelText('描述'), '去海边');
    fireEvent.change(screen.getByLabelText(/重要性/), { target: { value: '7' } });
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(knowledgeApi.createEvent).toHaveBeenCalled();
    });
  });

  it('creates a preference with all fields', async () => {
    vi.mocked(knowledgeApi.createPreference).mockResolvedValue({
      id: 2, category: '音乐', item: '爵士', attitude: '喜欢', reason: '放松',
    });
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('偏好'));
    await waitFor(() => {
      expect(screen.getByLabelText('类别')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('类别'), '音乐');
    await user.type(screen.getByLabelText('项目'), '爵士');
    await user.type(screen.getByLabelText('态度'), '喜欢');
    await user.type(screen.getByLabelText('原因'), '放松');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(knowledgeApi.createPreference).toHaveBeenCalled();
    });
  });

  it('creates an opinion with all fields', async () => {
    vi.mocked(knowledgeApi.createOpinion).mockResolvedValue({
      id: 2, topic: '环保', domain: '社会', stance: '支持', arguments: ['重要'], sensitivity: 2,
    });
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('观点'));
    await waitFor(() => {
      expect(screen.getByLabelText('话题')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('话题'), '环保');
    await user.type(screen.getByLabelText('领域'), '社会');
    await user.type(screen.getByLabelText('立场'), '支持');
    await user.type(screen.getByLabelText('论据 (逗号分隔)'), '重要,紧迫');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(knowledgeApi.createOpinion).toHaveBeenCalledWith(
        expect.objectContaining({
          topic: '环保',
          domain: '社会',
          stance: '支持',
          arguments: ['重要', '紧迫'],
        }),
      );
    });
  });

  it('shows error when loading fails', async () => {
    vi.mocked(knowledgeApi.listPersons).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    await waitFor(() => {
      expect(screen.getByText('加载失败')).toBeInTheDocument();
    });
  });

  it('shows error when create person fails', async () => {
    vi.mocked(knowledgeApi.createPerson).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByLabelText('姓名')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('姓名'), 'X');
    await user.type(screen.getByLabelText('关系'), 'Y');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('创建失败')).toBeInTheDocument();
    });
  });

  it('shows error when delete person fails', async () => {
    vi.mocked(knowledgeApi.deletePerson).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    const user = userEvent.setup();

    await waitFor(() => {
      expect(screen.getByText('Alice')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: '删除' }));

    await waitFor(() => {
      expect(screen.getByText('删除失败')).toBeInTheDocument();
    });
  });

  it('shows error when create event fails', async () => {
    vi.mocked(knowledgeApi.createEvent).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('事件'));
    await waitFor(() => {
      expect(screen.getByLabelText('标题')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('标题'), 'X');
    await user.type(screen.getByLabelText('日期'), '2026-01-01');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('创建失败')).toBeInTheDocument();
    });
  });

  it('shows error when create preference fails', async () => {
    vi.mocked(knowledgeApi.createPreference).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('偏好'));
    await waitFor(() => {
      expect(screen.getByLabelText('类别')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('类别'), 'X');
    await user.type(screen.getByLabelText('项目'), 'Y');
    await user.type(screen.getByLabelText('态度'), 'Z');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('创建失败')).toBeInTheDocument();
    });
  });

  it('shows error when create opinion fails', async () => {
    vi.mocked(knowledgeApi.createOpinion).mockRejectedValue(new Error('fail'));
    render(<Knowledge />);
    const user = userEvent.setup();

    await user.click(screen.getByText('观点'));
    await waitFor(() => {
      expect(screen.getByLabelText('话题')).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText('话题'), 'X');
    await user.type(screen.getByLabelText('立场'), 'Y');
    await user.click(screen.getByRole('button', { name: '添加' }));

    await waitFor(() => {
      expect(screen.getByText('创建失败')).toBeInTheDocument();
    });
  });
});
