import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/store/auth';
import * as userApi from '@/api/user';
import MBTITest from './MBTITest';
import GuideChat from './GuideChat';

interface ChatMessage {
  id: string;
  role: 'assistant' | 'user';
  content: string;
  highlight?: boolean;
}

interface OnboardingStep {
  key: string;
  label: string;
  messages: string[];
  highlight?: boolean;
  route?: string;
  actionLabel: string;
  skipLabel: string;
  component?: 'mbti' | 'guide-chat';
  module?: string; // 对话式引导的模块名
}

const STEPS: OnboardingStep[] = [
  {
    key: 'personality',
    label: 'MBTI人格测试',
    messages: [
      '首先，我强烈建议你完成「MBTI人格测试」。',
      '这是建立数字分身最重要的一步！通过完整的MBTI测试，AI 能更精准地理解和模拟你的个性特征、表达方式和思维习惯。',
      '⚠️ 强烈推荐完成此步骤，它将显著提升你的数字分身质量。',
    ],
    highlight: true,
    component: 'mbti',
    actionLabel: '开始MBTI测试',
    skipLabel: '稍后再说',
  },
  {
    key: 'memory',
    label: '记忆导入',
    messages: [
      '接下来是「记忆」模块。',
      '你可以记录重要的回忆和经历，让 AI 更了解你的过去。',
      '我会通过对话的方式引导你分享记忆，你可以随时添加更多内容。',
    ],
    component: 'guide-chat',
    module: 'memory',
    actionLabel: '开始记录',
    skipLabel: '跳过',
  },
  {
    key: 'knowledge',
    label: '知识库',
    messages: [
      '然后是「知识库」。',
      '在这里你可以告诉我你认识的人、你的兴趣爱好、专业技能等。',
      '让我通过对话来了解你的世界吧！',
    ],
    component: 'guide-chat',
    module: 'knowledge',
    actionLabel: '开始建立',
    skipLabel: '跳过',
  },
  {
    key: 'emotions',
    label: '情感分析',
    messages: [
      '「情感分析」模块能帮助 AI 理解你的情感模式。',
      '让我们聊聊你的情绪状态和情感处理方式。',
    ],
    component: 'guide-chat',
    module: 'emotions',
    actionLabel: '开始分享',
    skipLabel: '跳过',
  },
  {
    key: 'growth',
    label: '成长追踪',
    messages: [
      '「成长追踪」帮你记录数字分身的演变轨迹。',
      '告诉我你的成长目标和期望吧！',
    ],
    component: 'guide-chat',
    module: 'growth',
    actionLabel: '开始设定',
    skipLabel: '跳过',
  },
  {
    key: 'ethics',
    label: '伦理与数字遗嘱',
    messages: [
      '「伦理」模块让你掌控数字分身的未来。',
      '让我们讨论一下你对数据使用和隐私的期望。',
    ],
    component: 'guide-chat',
    module: 'ethics',
    actionLabel: '开始设置',
    skipLabel: '跳过',
  },
  {
    key: 'data',
    label: '数据导入',
    messages: [
      '最后是「数据导入」功能。',
      '你可以上传聊天记录、日记等文件，让 AI 从更多维度了解你，加速数字分身的成长。',
      '💡 提示：你可以在侧边栏的「数据导入」中上传文件，支持多种格式。',
    ],
    actionLabel: '了解了',
    skipLabel: '跳过',
  },
];

export default function Onboarding() {
  const { user, loadUser } = useAuth();
  const navigate = useNavigate();
  const [stepIndex, setStepIndex] = useState(0);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [showActions, setShowActions] = useState(false);
  const [completing, setCompleting] = useState(false);
  const [showingMBTI, setShowingMBTI] = useState(false);
  const [showingGuideChat, setShowingGuideChat] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const animatingRef = useRef(false);

  useEffect(() => {
    if (user?.onboarding_completed) {
      navigate('/app/chat', { replace: true });
      return;
    }
    showWelcome();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, showActions]);

  const addMessageWithDelay = (msgs: ChatMessage[], afterDone: () => void) => {
    animatingRef.current = true;
    let i = 0;
    const next = () => {
      if (i < msgs.length) {
        const msg = msgs[i];
        setMessages((prev) => [...prev, msg]);
        i++;
        setTimeout(next, 400);
      } else {
        animatingRef.current = false;
        afterDone();
      }
    };
    next();
  };

  const showWelcome = () => {
    const welcomeMsgs: ChatMessage[] = [
      { id: 'w1', role: 'assistant', content: `你好${user?.nickname ? `，${user.nickname}` : ''}！欢迎来到 AI Clone！` },
      { id: 'w2', role: 'assistant', content: '我是你的数字分身助手，接下来让我带你快速了解各个功能模块，帮你打造专属的数字分身。' },
      { id: 'w3', role: 'assistant', content: '每一步你都可以选择立即体验或跳过，之后随时可以在侧边栏中找到对应功能。' },
    ];
    addMessageWithDelay(welcomeMsgs, () => showStepMessages(0));
  };

  const showStepMessages = (idx: number) => {
    if (idx >= STEPS.length) {
      showComplete();
      return;
    }
    const step = STEPS[idx];
    const stepMsgs: ChatMessage[] = step.messages.map((content, i) => ({
      id: `step-${idx}-${i}`,
      role: 'assistant' as const,
      content,
      highlight: step.highlight && i === step.messages.length - 1,
    }));
    setShowActions(false);
    addMessageWithDelay(stepMsgs, () => setShowActions(true));
  };

  const showComplete = () => {
    const doneMsgs: ChatMessage[] = [
      { id: 'done1', role: 'assistant', content: '太好了！引导已全部完成。' },
      { id: 'done2', role: 'assistant', content: '现在你可以开始和你的数字分身对话了，它会随着你的使用变得越来越像你。祝你使用愉快！' },
    ];
    setShowActions(false);
    setStepIndex(STEPS.length);
    addMessageWithDelay(doneMsgs, () => setShowActions(true));
  };

  const handleAction = (action: 'go' | 'skip') => {
    const step = STEPS[stepIndex];
    const userMsg: ChatMessage = {
      id: `user-${stepIndex}`,
      role: 'user',
      content: action === 'go' ? step.actionLabel : step.skipLabel,
    };
    setMessages((prev) => [...prev, userMsg]);
    setShowActions(false);

    if (action === 'go') {
      // 如果是MBTI测试，显示测试组件
      if (step.component === 'mbti') {
        setShowingMBTI(true);
        return;
      }
      // 如果是对话式引导，显示GuideChat组件
      if (step.component === 'guide-chat') {
        setShowingGuideChat(true);
        return;
      }
      // 其他步骤直接进入下一步
    }

    const nextIdx = stepIndex + 1;
    setStepIndex(nextIdx);
    if (step.highlight && action === 'skip') {
      const warnMsg: ChatMessage = {
        id: `warn-${stepIndex}`,
        role: 'assistant',
        content: 'MBTI人格测试对数字分身的质量影响很大，建议你完成引导后尽快回来完成哦！',
      };
      addMessageWithDelay([warnMsg], () => showStepMessages(nextIdx));
    } else {
      showStepMessages(nextIdx);
    }
  };

  const handleBack = () => {
    if (stepIndex <= 0) return;

    const prevIdx = stepIndex - 1;
    setStepIndex(prevIdx);
    setShowActions(false);

    const backMsg: ChatMessage = {
      id: `back-${stepIndex}`,
      role: 'user',
      content: '返回上一步',
    };
    setMessages((prev) => [...prev, backMsg]);

    const confirmMsg: ChatMessage = {
      id: `back-confirm-${prevIdx}`,
      role: 'assistant',
      content: '好的，让我们回到上一步。',
    };
    addMessageWithDelay([confirmMsg], () => showStepMessages(prevIdx));
  };

  const handleMBTIComplete = (result: any) => {
    setShowingMBTI(false);
    const nextIdx = stepIndex + 1;
    setStepIndex(nextIdx);

    const successMsg: ChatMessage = {
      id: 'mbti-success',
      role: 'assistant',
      content: `太棒了！你的MBTI类型是 ${result.type}，这将帮助我更好地理解你。让我们继续下一步吧！`,
    };
    addMessageWithDelay([successMsg], () => showStepMessages(nextIdx));
  };

  const handleMBTISkip = () => {
    setShowingMBTI(false);
    const nextIdx = stepIndex + 1;
    setStepIndex(nextIdx);

    const warnMsg: ChatMessage = {
      id: 'mbti-skip-warn',
      role: 'assistant',
      content: 'MBTI人格测试对数字分身的质量影响很大，建议你完成引导后尽快回来完成哦！',
    };
    addMessageWithDelay([warnMsg], () => showStepMessages(nextIdx));
  };

  const handleGuideChatComplete = () => {
    setShowingGuideChat(false);
    const nextIdx = stepIndex + 1;
    setStepIndex(nextIdx);

    const successMsg: ChatMessage = {
      id: 'guide-success',
      role: 'assistant',
      content: '很好！让我们继续下一步吧！',
    };
    addMessageWithDelay([successMsg], () => showStepMessages(nextIdx));
  };

  const handleGuideChatSkip = () => {
    setShowingGuideChat(false);
    const nextIdx = stepIndex + 1;
    setStepIndex(nextIdx);
    showStepMessages(nextIdx);
  };

  const handleFinish = async () => {
    setCompleting(true);
    try {
      await userApi.completeOnboarding();
      await loadUser();
      navigate('/app/chat', { replace: true });
    } catch {
      navigate('/app/chat', { replace: true });
    }
  };

  const handleSkipAll = async () => {
    setCompleting(true);
    try {
      await userApi.completeOnboarding();
      await loadUser();
      navigate('/app/chat', { replace: true });
    } catch {
      navigate('/app/chat', { replace: true });
    }
  };

  const isFinished = stepIndex >= STEPS.length;
  const currentStep = isFinished ? null : STEPS[stepIndex];

  // 如果正在显示MBTI测试
  if (showingMBTI) {
    return (
      <div className="onboarding-page">
        <div className="onboarding-container">
          <div className="onboarding-header">
            <div className="onboarding-progress">
              <span className="onboarding-progress-text">
                MBTI 人格测试
              </span>
            </div>
          </div>
          <MBTITest onComplete={handleMBTIComplete} onSkip={handleMBTISkip} />
        </div>
      </div>
    );
  }

  // 如果正在显示对话式引导
  if (showingGuideChat && currentStep?.module) {
    return (
      <div className="onboarding-page">
        <div className="onboarding-container">
          <div className="onboarding-header">
            <div className="onboarding-progress">
              <span className="onboarding-progress-text">
                {currentStep.label}
              </span>
            </div>
          </div>
          <GuideChat
            module={currentStep.module}
            onComplete={handleGuideChatComplete}
            onSkip={handleGuideChatSkip}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="onboarding-page">
      <div className="onboarding-container">
        <div className="onboarding-header">
          <div className="onboarding-progress">
            <span className="onboarding-progress-text">
              引导 {Math.min(stepIndex + 1, STEPS.length)} / {STEPS.length}
            </span>
            <div className="onboarding-progress-bar">
              <div
                className="onboarding-progress-fill"
                style={{ width: `${(Math.min(stepIndex + 1, STEPS.length) / STEPS.length) * 100}%` }}
              />
            </div>
          </div>
          {!isFinished && (
            <button className="btn btn-sm onboarding-skip-all" onClick={handleSkipAll} disabled={completing}>
              跳过引导
            </button>
          )}
        </div>

        <div className="onboarding-chat">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`onboarding-msg onboarding-msg-${msg.role}${msg.highlight ? ' onboarding-msg-highlight' : ''}`}
            >
              {msg.role === 'assistant' && <div className="onboarding-avatar">AI</div>}
              <div className="onboarding-bubble">{msg.content}</div>
            </div>
          ))}

          {showActions && !isFinished && currentStep && (
            <div className="onboarding-actions">
              {stepIndex > 0 && (
                <button className="btn btn-secondary" onClick={handleBack}>
                  返回上一步
                </button>
              )}
              <button
                className={`btn ${currentStep.highlight ? 'btn-danger' : 'btn-primary'}`}
                onClick={() => handleAction('go')}
              >
                {currentStep.actionLabel}
              </button>
              <button className="btn" onClick={() => handleAction('skip')}>
                {currentStep.skipLabel}
              </button>
            </div>
          )}

          {showActions && isFinished && (
            <div className="onboarding-actions">
              <button className="btn btn-primary" onClick={handleFinish} disabled={completing}>
                {completing ? '正在进入...' : '开始对话'}
              </button>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>
    </div>
  );
}
