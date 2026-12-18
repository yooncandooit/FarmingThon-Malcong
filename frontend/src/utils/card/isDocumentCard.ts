import type { TChatCard, TDocumentCard } from '@/types/card/TChatCard';

export const isDocumentCard = (card: TChatCard): card is TDocumentCard => 'type' in card && card.type === 'document';
