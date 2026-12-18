import type { SupportCard } from '@/types/api';
import type { TChatCard } from '@/types/card/TChatCard';
import type { THelpCard } from '@/types/card/THelpCard';
import type { TStreamCard } from '@/types/chat/TChat';

const toHelpCard = (card: SupportCard): THelpCard => ({
  id: card.id,
  kind: 'support',
  serviceId: card.serviceId,
  title: card.serviceName,
  summary: card.summary ?? undefined,
  nextAction: card.nextAction ?? `${card.phone ?? card.verifyAt}에 지원 대상인지 물어보기`,
  contact: card.phone ? { name: card.agency ?? card.serviceName, phone: card.phone } : undefined,
  reason: card.reason ?? undefined,
  conditions: card.conditions,
  verifyAt: card.verifyAt,
  source: card.source,
});

export const toChatCards = (cards: TStreamCard[]): TChatCard[] =>
  cards.flatMap((card): TChatCard[] => {
    if (!('type' in card)) return [card];
    if (card.type === 'emergency') return [];
    return [card.type === 'support' ? toHelpCard(card) : card];
  });
