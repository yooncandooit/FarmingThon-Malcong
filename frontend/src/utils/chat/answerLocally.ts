import {
  MAKE_PREP,
  PREP_READY,
  SAFE_NOW,
  SAFE_NOW_REPLY,
  SEE_DOCUMENTS,
  TALK_MORE,
  TALK_MORE_REPLY,
} from '@/constants/chat';
import { useSessionStore } from '@/stores/sessionStore';
import type { TChatCard } from '@/types/card/TChatCard';
import { isDocumentCard } from '@/utils/card/isDocumentCard';
import { makePrepSheet } from '@/utils/prep/makePrepSheet';

const HOUSING_BENEFIT_ID = 'WLF00003201';

const canSeeDocuments = (cards: TChatCard[]) =>
  !cards.some(isDocumentCard) && cards.some((card) => 'serviceId' in card && card.serviceId === HOUSING_BENEFIT_ID);

export const answerLocally = (text: string) => {
  const { convState, cards, crisisKind, editedSentence, isSentenceSkipped, addMessage, leaveCrisis, receivePrep } =
    useSessionStore.getState();

  if (text === SAFE_NOW && crisisKind && crisisKind !== 'selfharm') {
    leaveCrisis();
    addMessage({ role: 'assistant', text: SAFE_NOW_REPLY });
    return true;
  }
  if (text === TALK_MORE) {
    addMessage({ role: 'assistant', text: TALK_MORE_REPLY });
    return true;
  }
  const summary = convState?.prepItems.situationSummary;
  if ((text === MAKE_PREP || /준비서/.test(text)) && convState && summary) {
    receivePrep(makePrepSheet(convState, cards, { editedSentence, isSentenceSkipped }), summary);
    addMessage({
      role: 'assistant',
      text: PREP_READY,
      hasPrep: true,
      quickReplies: canSeeDocuments(cards) ? [SEE_DOCUMENTS, TALK_MORE] : undefined,
    });
    return true;
  }
  return false;
};
