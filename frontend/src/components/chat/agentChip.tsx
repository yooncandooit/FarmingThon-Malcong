import { Check, Plus } from 'lucide-react';

import Chip from '@/components/common/feedback/chip';
import type { TAgent } from '@/types/chat/TChat';

const AGENT_LABEL: Record<TAgent, string> = {
  livelihood: '생계 도우미',
  legal: '법률 도우미',
  review: '정보 확인',
};

export default function AgentChip({ agent, isNew = false }: { agent: TAgent; isNew?: boolean }) {
  return (
    <Chip tone={isNew ? 'pea' : 'outline'} className={isNew ? 'animate-fade-in-up' : undefined}>
      {isNew ? <Plus size={12} aria-hidden /> : <Check size={12} aria-hidden />}
      {AGENT_LABEL[agent]}
      {isNew && ' 합류'}
    </Chip>
  );
}
