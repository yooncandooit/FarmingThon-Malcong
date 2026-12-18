import {
  FIRST_SENTENCE_FALLBACK,
  FIRST_SENTENCE_FALLBACK_PLAIN,
  MAKE_PREP,
  NO_REPLY,
  NO_REPLY_WITH_CARDS,
} from '@/constants/chat';
import { emergencyKindForCategory } from '@/constants/emergency';
import { getConvState, useSessionStore } from '@/stores/sessionStore';
import type { Crisis } from '@/types/api';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TChatEvent, TChatMessage, TStreamCard } from '@/types/chat/TChat';
import { isDocumentCard } from '@/utils/card/isDocumentCard';
import { isSafetyCard } from '@/utils/card/isSafetyCard';
import { keepFirstSentence } from '@/utils/card/keepFirstSentence';
import { toChatCards } from '@/utils/card/toChatCards';

import { showEmergency } from './showEmergency';

type TDoneEvent = Extract<TChatEvent, { type: 'done' }>;

const getKeptCards = () => {
  const { messages, cards } = useSessionStore.getState();
  const askedAt = messages.findLastIndex((message) => message.role === 'user');
  const idsOf = (list: TChatMessage[]) =>
    new Set(list.flatMap((message) => message.cards ?? []).map((card) => card.id));
  const before = idsOf(messages.slice(0, askedAt + 1));
  const failed = idsOf(messages.slice(askedAt + 1));
  return cards.filter((card) => before.has(card.id) || !failed.has(card.id));
};

export const makeChatTurn = () => {
  const store = useSessionStore.getState;
  const shownIds = new Set(
    store()
      .messages.findLast((message) => message.cards)
      ?.cards?.map((card) => card.id),
  );
  const keptCards = getKeptCards();
  const isRetry = Boolean(store().messages.at(-1)?.canRetry);
  let crisis: Crisis | null = null;
  let answerId: string | null = null;
  let cards: TChatCard[] = [];
  let hasNewCards = false;
  let isDone = false;

  const answer = (patch: Partial<TChatMessage>) => {
    if (answerId) store().updateMessage(answerId, patch);
    else answerId = store().addMessage({ role: 'assistant', text: '', ...patch });
  };

  const showCards = (next: TChatCard[]) => {
    cards = next;
    store().receiveCards(next, keptCards);
    hasNewCards = next.some((card) => !shownIds.has(card.id));
    if (crisis?.level === 'urgent') return;
    if (hasNewCards || answerId) answer({ cards: hasNewCards ? next : undefined });
  };

  const keepState = () => {
    const prev = getConvState();
    store().setConvState({
      ...prev,
      concernRaised: prev.concernRaised || cards.some(isSafetyCard),
      noCall: prev.noCall || Boolean(crisis?.noCall),
      docServiceId: cards.find(isDocumentCard)?.serviceId ?? prev.docServiceId,
    });
  };

  const receiveCards = (received: TStreamCard[]) => {
    const emergency = received.find((card) => 'type' in card && card.type === 'emergency');
    if (crisis?.level === 'urgent' && emergency && 'policeStation' in emergency && emergency.policeStation) {
      answer({ nearbyPolice: emergency.policeStation });
    }
    showCards(keepFirstSentence(toChatCards(received), store().cards));
    keepState();
  };

  const pickQuickReplies = ({ quickReplies, state }: TDoneEvent) => {
    const options = quickReplies.filter((option) => option !== MAKE_PREP || state.prepItems.situationSummary);
    return options.length > 0 ? options : undefined;
  };

  const fillFirstSentenceFallback = () => {
    if (!cards.some((card) => isSafetyCard(card) && card.firstSentence === null)) return;
    const fallback = store().convState?.noCall ? FIRST_SENTENCE_FALLBACK : FIRST_SENTENCE_FALLBACK_PLAIN;
    showCards(
      cards.map((card) =>
        isSafetyCard(card) && card.firstSentence === null
          ? { ...card, firstSentence: fallback, firstSentenceIsFallback: true }
          : card,
      ),
    );
  };

  const finish = (event: TDoneEvent) => {
    isDone = true;
    store().setConvState(event.state);
    if (crisis?.level === 'urgent') return;
    const { followupQuestion, retryHint: canRetry } = event;
    if (canRetry) fillFirstSentenceFallback();
    const quickReplies = pickQuickReplies(event);
    answer({
      text: event.reply,
      canRetry,
      notice: event.notice ?? undefined,
      quickReplies: followupQuestion ? undefined : quickReplies,
    });
    if (followupQuestion) store().addMessage({ role: 'assistant', text: followupQuestion, canRetry, quickReplies });
  };

  return {
    receive: (event: TChatEvent) => {
      if (event.type === 'crisis') {
        crisis = event.crisis;
        if (crisis.level === 'urgent') answerId = showEmergency(emergencyKindForCategory(crisis.category));
      }
      if (event.type === 'agent_joined' && !store().agents.includes(event.agent)) {
        store().joinAgent(event.agent);
        store().addMessage({ role: 'assistant', text: '', joinedAgent: event.agent });
      }
      if (event.type === 'cards') receiveCards(event.cards);
      if (event.type === 'done') finish(event);
      if (event.type === 'error') throw new Error(event.code);
    },

    fail: () => {
      if (isDone || crisis?.level === 'urgent') return;
      fillFirstSentenceFallback();
      answer({ text: cards.length > 0 ? NO_REPLY_WITH_CARDS : NO_REPLY, canRetry: true });
    },

    isDone: () => isDone,

    shouldOfferPrep: () => {
      const { convState, messages, prep, prepSummary } = store();
      const newCards = cards.filter((card) => !shownIds.has(card.id));
      if (prep && newCards.every(isDocumentCard)) return false;
      const summary = convState?.prepItems.situationSummary;
      const last = messages.at(-1);
      return Boolean(
        summary &&
        summary !== prepSummary &&
        (hasNewCards || (isRetry && cards.length > 0)) &&
        crisis?.level !== 'urgent' &&
        !convState?.noCall &&
        last?.id === answerId &&
        !last?.canRetry &&
        !last?.quickReplies,
      );
    },
  };
};
