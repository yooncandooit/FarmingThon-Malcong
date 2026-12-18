import type { TChatCard, TSafetyCard } from '@/types/card/TChatCard';

export const isSafetyCard = (card: TChatCard): card is TSafetyCard => 'type' in card && card.type === 'safety';
