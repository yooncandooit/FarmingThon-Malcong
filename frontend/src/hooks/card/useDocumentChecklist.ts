import { DOCUMENT_GUIDES } from '@/constants/documentGuide';
import { useChecklistStore } from '@/stores/checklistStore';
import type { TDocumentCard } from '@/types/card/TChatCard';

const NONE: string[] = [];

export default function useDocumentChecklist({ id, bringDocs }: TDocumentCard) {
  const checked = useChecklistStore((state) => state.checked[id] ?? NONE);
  const toggle = useChecklistStore((state) => state.toggle);
  const clearCard = useChecklistStore((state) => state.clearCard);

  const required = bringDocs.filter((doc) => !DOCUMENT_GUIDES[doc.name]?.isOnRequest);
  const onRequest = bringDocs.filter((doc) => DOCUMENT_GUIDES[doc.name]?.isOnRequest);

  return {
    required,
    onRequest,
    readyCount: required.filter((doc) => checked.includes(doc.name)).length,
    hasChecked: checked.length > 0,
    isChecked: (name: string) => checked.includes(name),
    toggle: (name: string) => toggle(id, name),
    clear: () => clearCard(id),
  };
}
