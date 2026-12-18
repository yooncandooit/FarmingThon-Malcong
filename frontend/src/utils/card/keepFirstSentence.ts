import type { TChatCard } from '@/types/card/TChatCard';

import { isSafetyCard } from './isSafetyCard';

export const keepFirstSentence = (received: TChatCard[], previous: TChatCard[]) => {
  const made = previous.filter(isSafetyCard).find((card) => card.firstSentence && !card.firstSentenceIsFallback);
  if (!made) return received;
  return received.map((card) =>
    isSafetyCard(card) && (!card.firstSentence || card.firstSentenceIsFallback)
      ? { ...card, firstSentence: made.firstSentence, firstSentenceIsFallback: false }
      : card,
  );
};
