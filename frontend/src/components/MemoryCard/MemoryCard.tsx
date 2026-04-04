import type { Memory } from '@/types';

interface Props {
  memory: Memory;
  onDelete: (id: number) => void;
}

export default function MemoryCard({ memory, onDelete }: Props) {
  return (
    <div className="memory-card">
      <div className="memory-card-header">
        <span className="memory-type-badge">{memory.memory_type}</span>
        <span className="memory-importance">重要度: {memory.importance}</span>
      </div>
      <p className="memory-card-content">{memory.content}</p>
      <div className="memory-card-footer">
        <span className="memory-source">来源: {memory.source}</span>
        <time>{new Date(memory.created_at).toLocaleDateString()}</time>
        <button className="btn btn-danger btn-sm" onClick={() => onDelete(memory.id)}>
          删除
        </button>
      </div>
    </div>
  );
}
