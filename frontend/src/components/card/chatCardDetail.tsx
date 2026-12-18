import type { TChatCard } from '@/types/card/TChatCard';
import { isDocumentCard } from '@/utils/card/isDocumentCard';
import { isSafetyCard } from '@/utils/card/isSafetyCard';

import DocumentCardDetail from './documentCardDetail';
import HelpCardDetail from './helpCardDetail';
import SafetyCardDetail from './safetyCardDetail';

export default function ChatCardDetail({ card }: { card: TChatCard }) {
  if (isSafetyCard(card)) return <SafetyCardDetail card={card} />;
  if (isDocumentCard(card)) return <DocumentCardDetail card={card} />;
  return <HelpCardDetail card={card} />;
}
