import { useSessionStore } from '@/stores/sessionStore';
import type { TChatCard } from '@/types/card/TChatCard';

export default function useLatestCards(cards: TChatCard[]) {
  const received = useSessionStore((state) => state.cards);
  return cards.map((card) => received.find((item) => item.id === card.id) ?? card);
}
