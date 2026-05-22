import React, { useState, useRef, useEffect, useCallback } from 'react';

interface ReviewEvent {
  type: string;
  data: any;
}

interface AgentStatus {
  id: string;
  name: string;
  icon: string;
  status: 'idle' | 'processing' | 'done' | 'error';
  progress?: string;
}

const defaultCode = `# 示例：Python 快速排序
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)

# 使用示例
data = [3, 6, 8, 10, 1, 2, 1]
result = quicksort(data)
print(f"排序结果: {result}")

# 数据库查询（示例安全问题）
import sqlite3
def get_user(name):
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE name = '{name}'"
    cursor.execute(query)
    return cursor.fetchall()
`;

const agentColors: Record<string, string> = {
  security: '#ef4444',
  performance: '#f59e0b',
  quality: '#3b82f6',
  summary: '#10b981',
};

const agentIcons: Record<string, string> = {
  security: '🛡️',
  performance: '⚡',
  quality: '📊',
  summary: '📝',
};

const agentNames: Record<string, string> = {
  security: 'Security Reviewer',
  performance: 'Performance Reviewer',
  quality: 'Quality Reviewer',
  summary: 'Summary Reviewer',
};

export default function App() {
  const [code, setCode] = useState(defaultCode);
  const [language, setLanguage] = useState('python');
  const [filename, setFilename] = useState('example.py');
  const [isReviewing, setIsReviewing] = useState(false);
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStatus>>({});
  const [reviewResult, setReviewResult] = useState('');
  const [currentAgent, setCurrentAgent] = useState('');
  const resultRef = useRef<HTMLDivElement>(null);

  const updateAgent = useCallback((id: string, status: AgentStatus['status'], progress?: string) => {
    setAgentStatuses(prev => ({
      ...prev,
      [id]: { id, name: agentNames[id] || id, icon: agentIcons[id] || '🔍', status, progress }
    }));
  }, []);

  const resetAgents = useCallback(() => {
    const agents = ['security', 'performance', 'quality', 'summary'];
    const initial: Record<string, AgentStatus> = {};
    agents.forEach(id => {
      initial[id] = { id, name: agentNames[id], icon: agentIcons[id], status: 'idle' };
    });
    setAgentStatuses(initial);
  }, []);

  useEffect(() => { resetAgents(); }, [resetAgents]);

  const handleReview = async () => {
    if (!code.trim() || isReviewing) return;
    setIsReviewing(true);
    setReviewResult('');
    resetAgents();

    try {
      const res = await fetch('/api/review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, language, filename, stream: true }),
      });

      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const reader = res.body?.getReader();
      if (!reader) throw new Error('No reader');

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          try {
            const event: ReviewEvent = JSON.parse(line.slice(6));
            switch (event.type) {
              case 'step_start':
                setCurrentAgent(event.data.agent_id);
                updateAgent(event.data.agent_id, 'processing');
                break;
              case 'step_chunk':
                setReviewResult(prev => prev + event.data.chunk);
                break;
              case 'step_complete':
                updateAgent(event.data.agent_id, 'done');
                break;
              case 'step_error':
                updateAgent(event.data.agent_id, 'error', event.data.error);
                break;
              case 'done':
                setCurrentAgent('');
                break;
            }
          } catch {}
        }
      }
    } catch (err: any) {
      setReviewResult(`请求失败: ${err.message}`);
    }

    setIsReviewing(false);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      {/* Header */}
      <header style={{
        height: 56, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 24px', borderBottom: '1px solid rgba(255,255,255,0.06)',
        background: 'rgba(10,10,26,0.8)', backdropFilter: 'blur(20px)', zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8,
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 16, fontWeight: 700, color: '#fff',
          }}>CR</div>
          <span style={{ fontWeight: 600, fontSize: 16, color: '#fff' }}>AI Code Review Agent</span>
        </div>
        <div style={{ fontSize: 13, color: '#888' }}>多智能体协作代码审查系统</div>
      </header>

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* Left: Code Input */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: 20, gap: 16 }}>
          {/* Controls */}
          <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
            <div style={{ flex: 1 }}>
              <label style={{ fontSize: 12, color: '#888', marginBottom: 4, display: 'block' }}>文件名</label>
              <input
                value={filename}
                onChange={e => setFilename(e.target.value)}
                style={{
                  width: '100%', padding: '8px 12px', borderRadius: 8,
                  border: '1px solid rgba(255,255,255,0.1)', background: 'rgba(255,255,255,0.03)',
                  color: '#fff', fontSize: 13, outline: 'none', fontFamily: 'JetBrains Mono, monospace',
                }}
              />
            </div>
            <div style={{ width: 140 }}>
              <label style={{ fontSize: 12, color: '#888', marginBottom: 4, display: 'block' }}>语言</label>
              <select
                value={language}
                onChange={e => setLanguage(e.target.value)}
                style={{
                  width: '100%', padding: '8px 12px', borderRadius: 8,
                  border: '1px solid rgba(255,255,255,0.1)', background: '#1a1a2e',
                  color: '#fff', fontSize: 13, outline: 'none',
                }}
              >
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
                <option value="typescript">TypeScript</option>
                <option value="go">Go</option>
                <option value="rust">Rust</option>
                <option value="java">Java</option>
              </select>
            </div>
            <button
              onClick={handleReview}
              disabled={isReviewing}
              style={{
                marginTop: 18, padding: '8px 24px', borderRadius: 8,
                background: isReviewing ? '#555' : 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                color: '#fff', border: 'none', fontSize: 13, fontWeight: 500,
                cursor: isReviewing ? 'not-allowed' : 'pointer',
              }}
            >
              {isReviewing ? '审查中...' : '开始审查'}
            </button>
          </div>

          {/* Code Editor */}
          <textarea
            value={code}
            onChange={e => setCode(e.target.value)}
            className="code-editor"
            style={{ flex: 1, minHeight: 300 }}
            placeholder="粘贴代码..."
            spellCheck={false}
          />
        </div>

        {/* Right: Agent Status + Result */}
        <div style={{
          width: 520, borderLeft: '1px solid rgba(255,255,255,0.06)',
          background: 'rgba(10,10,26,0.6)', display: 'flex', flexDirection: 'column',
        }}>
          {/* Agent Status */}
          <div style={{ padding: 16, borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#666', textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: 12 }}>
              审查 Agent 状态
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
              {Object.values(agentStatuses).map(agent => (
                <div
                  key={agent.id}
                  className={`agent-card ${agent.status}`}
                  style={{ display: 'flex', alignItems: 'center', gap: 10, padding: 10 }}
                >
                  <div style={{
                    width: 32, height: 32, borderRadius: 8,
                    background: `${agentColors[agent.id]}22`,
                    display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 16,
                  }}>
                    {agent.icon}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: 12, fontWeight: 500 }}>{agent.name.split(' ')[0]}</div>
                    <div style={{
                      fontSize: 11,
                      color: agent.status === 'processing' ? agentColors[agent.id] :
                             agent.status === 'done' ? '#10b981' :
                             agent.status === 'error' ? '#ef4444' : '#666',
                    }}>
                      {agent.status === 'processing' ? '审查中...' :
                       agent.status === 'done' ? '完成' :
                       agent.status === 'error' ? '出错' : '等待中'}
                    </div>
                  </div>
                  <div style={{
                    width: 6, height: 6, borderRadius: '50%',
                    background: agent.status === 'processing' ? agentColors[agent.id] :
                                agent.status === 'done' ? '#10b981' : '#555',
                    boxShadow: agent.status === 'processing' ? `0 0 8px ${agentColors[agent.id]}` : 'none',
                    animation: agent.status === 'processing' ? 'pulse 1s infinite' : undefined,
                  }} />
                </div>
              ))}
            </div>
          </div>

          {/* Review Result */}
          <div style={{ flex: 1, overflowY: 'auto', padding: 16 }}>
            {reviewResult ? (
              <div ref={resultRef} className="review-content" style={{ whiteSpace: 'pre-wrap' }}>
                {reviewResult}
              </div>
            ) : (
              <div style={{ textAlign: 'center', color: '#555', marginTop: 60 }}>
                <div style={{ fontSize: 40, marginBottom: 12 }}>🔍</div>
                <div style={{ fontSize: 13 }}>粘贴代码并点击"开始审查"</div>
                <div style={{ fontSize: 12, marginTop: 8, color: '#444' }}>
                  4 个 Agent 将协作完成安全、性能、质量审查
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
