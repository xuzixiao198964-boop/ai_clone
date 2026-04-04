import { useState, useEffect, useRef } from 'react';
import client from '@/api/client';

interface Option {
  value: string;
  text: string;
}

interface Question {
  question_id: string;
  dimension: string;
  dimension_name: string;
  question_text: string;
  options: Option[];
  progress: {
    current: number;
    total: number;
  };
}

interface MBTIResult {
  type: string;
  scores: {
    EI: { E: number; I: number; preference: string };
    SN: { S: number; N: number; preference: string };
    TF: { T: number; F: number; preference: string };
    JP: { J: number; P: number; preference: string };
  };
  big_five: {
    extraversion: number;
    openness: number;
    conscientiousness: number;
    agreeableness: number;
    neuroticism: number;
  };
  description: string;
}

interface ChatMessage {
  id: string;
  role: 'assistant' | 'user';
  content: string;
  isQuestion?: boolean;
}

interface MBTITestProps {
  onComplete: (result: MBTIResult) => void;
  onSkip: () => void;
}

export default function MBTITest({ onComplete, onSkip }: MBTITestProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [currentQuestion, setCurrentQuestion] = useState<Question | null>(null);
  const [showOptions, setShowOptions] = useState(false);
  const [loading, setLoading] = useState(false);
  const [testStarted, setTestStarted] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, showOptions]);

  useEffect(() => {
    showWelcome();
  }, []);

  const showWelcome = () => {
    const welcomeMsgs: ChatMessage[] = [
      {
        id: 'w1',
        role: 'assistant',
        content: '欢迎来到 MBTI 人格测试！',
      },
      {
        id: 'w2',
        role: 'assistant',
        content: '这个测试将帮助我更好地了解你的性格特征。测试共有16个问题，分为4个维度：',
      },
      {
        id: 'w3',
        role: 'assistant',
        content: '• 能量来源（外向 vs 内向）\n• 信息获取（感觉 vs 直觉）\n• 决策方式（思考 vs 情感）\n• 生活方式（判断 vs 知觉）',
      },
      {
        id: 'w4',
        role: 'assistant',
        content: '请根据你的真实感受选择最符合你的选项。没有对错之分，只是了解真实的你。',
      },
    ];

    let i = 0;
    const addNext = () => {
      if (i < welcomeMsgs.length) {
        setMessages((prev) => [...prev, welcomeMsgs[i]]);
        i++;
        setTimeout(addNext, 500);
      } else {
        setShowOptions(true);
      }
    };
    addNext();
  };

  const startTest = async () => {
    setShowOptions(false);
    setTestStarted(true);

    const userMsg: ChatMessage = {
      id: 'start-user',
      role: 'user',
      content: '开始测试',
    };
    setMessages((prev) => [...prev, userMsg]);

    setLoading(true);
    try {
      const question = await client.post('/mbti/start');

      setTimeout(() => {
        const assistantMsg: ChatMessage = {
          id: 'q-intro',
          role: 'assistant',
          content: `好的，让我们开始吧！\n\n【${question.dimension_name}】第 ${question.progress.current} / ${question.progress.total} 题`,
        };
        setMessages((prev) => [...prev, assistantMsg]);

        setTimeout(() => {
          const questionMsg: ChatMessage = {
            id: question.question_id,
            role: 'assistant',
            content: question.question_text,
            isQuestion: true,
          };
          setMessages((prev) => [...prev, questionMsg]);
          setCurrentQuestion(question);
          setShowOptions(true);
          setLoading(false);
        }, 400);
      }, 300);
    } catch (error) {
      console.error('Failed to start test:', error);
      setLoading(false);
    }
  };

  const submitAnswer = async (option: Option) => {
    if (!currentQuestion) return;

    setShowOptions(false);
    setLoading(true);

    const userMsg: ChatMessage = {
      id: `answer-${currentQuestion.question_id}`,
      role: 'user',
      content: option.text,
    };
    setMessages((prev) => [...prev, userMsg]);

    try {
      const result = await client.post('/mbti/answer', {
        question_id: currentQuestion.question_id,
        answer: option.value,
      });

      if (result.completed) {
        // 测试完成
        setTimeout(() => {
          const completionMsg: ChatMessage = {
            id: 'completion',
            role: 'assistant',
            content: '太棒了！测试已完成，正在分析你的人格类型...',
          };
          setMessages((prev) => [...prev, completionMsg]);

          setTimeout(() => {
            const resultMsg: ChatMessage = {
              id: 'result',
              role: 'assistant',
              content: `你的 MBTI 类型是：**${result.result.type}**\n\n${result.result.description}\n\n这个结果将帮助我更好地理解你的性格特征，让数字分身更像你！`,
            };
            setMessages((prev) => [...prev, resultMsg]);
            setLoading(false);
            setShowOptions(true);
            setCurrentQuestion(null);

            // 通知父组件测试完成
            setTimeout(() => {
              onComplete(result.result);
            }, 2000);
          }, 1000);
        }, 300);
      } else {
        // 继续下一题
        setTimeout(() => {
          const nextIntro: ChatMessage = {
            id: `q-intro-${result.question_id}`,
            role: 'assistant',
            content: `【${result.dimension_name}】第 ${result.progress.current} / ${result.progress.total} 题`,
          };
          setMessages((prev) => [...prev, nextIntro]);

          setTimeout(() => {
            const questionMsg: ChatMessage = {
              id: result.question_id,
              role: 'assistant',
              content: result.question_text,
              isQuestion: true,
            };
            setMessages((prev) => [...prev, questionMsg]);
            setCurrentQuestion(result);
            setShowOptions(true);
            setLoading(false);
          }, 400);
        }, 300);
      }
    } catch (error) {
      console.error('Failed to submit answer:', error);
      setLoading(false);
    }
  };

  const handleSkip = () => {
    const skipMsg: ChatMessage = {
      id: 'skip',
      role: 'user',
      content: '跳过测试',
    };
    setMessages((prev) => [...prev, skipMsg]);

    const warnMsg: ChatMessage = {
      id: 'skip-warn',
      role: 'assistant',
      content: '好的，你可以稍后在「性格管理」页面完成测试。不过强烈建议完成测试，这对数字分身的质量影响很大哦！',
    };
    setMessages((prev) => [...prev, warnMsg]);

    setTimeout(() => {
      onSkip();
    }, 1500);
  };

  return (
    <div className="mbti-test">
      <div className="mbti-chat">
        {messages.filter(msg => msg && msg.role).map((msg) => (
          <div
            key={msg.id}
            className={`onboarding-msg onboarding-msg-${msg.role}${
              msg.isQuestion ? ' onboarding-msg-highlight' : ''
            }`}
          >
            {msg.role === 'assistant' && <div className="onboarding-avatar">AI</div>}
            <div className="onboarding-bubble" style={{ whiteSpace: 'pre-line' }}>
              {msg.content}
            </div>
          </div>
        ))}

        {showOptions && !testStarted && (
          <div className="onboarding-actions">
            <button className="btn btn-primary" onClick={startTest}>
              开始测试
            </button>
            <button className="btn" onClick={handleSkip}>
              跳过
            </button>
          </div>
        )}

        {showOptions && testStarted && currentQuestion && (
          <div className="mbti-options">
            {currentQuestion.options.map((option, index) => (
              <button
                key={index}
                className="mbti-option-btn"
                onClick={() => submitAnswer(option)}
                disabled={loading}
              >
                <span className="mbti-option-label">{String.fromCharCode(65 + index)}.</span>
                <span className="mbti-option-text">{option.text}</span>
              </button>
            ))}
          </div>
        )}

        {loading && (
          <div className="onboarding-msg onboarding-msg-assistant">
            <div className="onboarding-avatar">AI</div>
            <div className="onboarding-bubble">
              <span className="loading-dots">思考中...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>
    </div>
  );
}
