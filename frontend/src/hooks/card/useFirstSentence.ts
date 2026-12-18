import { useSessionStore } from '@/stores/sessionStore';
import type { TSafetyCard } from '@/types/card/TChatCard';

export default function useFirstSentence(card: TSafetyCard) {
  const edited = useSessionStore((state) => state.editedSentence);
  const editSentence = useSessionStore((state) => state.editSentence);
  const isSkipped = useSessionStore((state) => state.isSentenceSkipped);
  const skipSentence = useSessionStore((state) => state.skipSentence);

  return {
    sentence: edited ?? card.firstSentence ?? '',
    isPreparing: edited === null && card.firstSentence === null,
    isFallback: card.firstSentenceIsFallback,
    isSkipped,
    editSentence,
    skipSentence,
  };
}
