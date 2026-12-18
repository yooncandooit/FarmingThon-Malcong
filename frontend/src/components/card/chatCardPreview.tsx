import type { TChatCard } from '@/types/card/TChatCard';
import { isDocumentCard } from '@/utils/card/isDocumentCard';
import { isSafetyCard } from '@/utils/card/isSafetyCard';

import DocumentCardPreview from './documentCardPreview';
import HelpCardPreview from './helpCardPreview';
import SafetyCardPreview from './safetyCardPreview';

export default function ChatCardPreview({ card, onOpen }: { card: TChatCard; onOpen: (card: TChatCard) => void }) {
  if (isSafetyCard(card)) return <SafetyCardPreview card={card} onOpen={onOpen} />;
  if (isDocumentCard(card)) return <DocumentCardPreview card={card} onOpen={onOpen} />;
  return <HelpCardPreview card={card} onOpen={onOpen} />;
}
