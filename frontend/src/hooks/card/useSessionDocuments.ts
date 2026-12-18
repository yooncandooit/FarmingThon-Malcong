import { useSessionStore } from '@/stores/sessionStore';
import { isDocumentCard } from '@/utils/card/isDocumentCard';

export default function useSessionDocuments() {
  return useSessionStore((state) => state.cards).filter(isDocumentCard);
}
