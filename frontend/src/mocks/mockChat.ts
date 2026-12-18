import { NO_REPLY } from '@/constants/chat';
import type { ConvState } from '@/types/api';
import type { TChatEvent, TChatRequest, TStreamCard } from '@/types/chat/TChat';
import { isSafetyCard } from '@/utils/card/isSafetyCard';
import { detectCrisis } from '@/utils/safety/detectCrisis';
import { wait } from '@/utils/wait';

import { DOCUMENT_HOUSING_BENEFIT } from './mockDocumentCards';
import { makePrepItems } from './mockPrep';
import { cannotCall, makeSafetyCard } from './mockSafetyCard';
import { comfortReply, simpleReply, type TTalkReply } from './mockTalk';
import { TOPIC_REPLIES } from './mockTopicReplies';
import { findTopic, isSafetyTopic } from './mockTopics';

const AI_OFF_REPLY = '지금은 AI 설명을 불러오지 못했어요. 찾은 안내는 그대로 볼 수 있어요.';
const ASK_MORE: TTalkReply = {
  text: '이야기해 줘서 고마워요. 어떤 점이 가장 힘든지 조금만 더 들려줄래요?',
  quickReplies: ['생활비가 걱정돼요', '지낼 곳이 걱정돼요', '가족 때문에 힘들어요'],
};

const talk = (text: string, pastTexts: string[]) => {
  const isComforting = pastTexts.some((past) => detectCrisis(past) === 'selfharm');
  return (isComforting ? comfortReply(text) : simpleReply(text)) ?? ASK_MORE;
};

const withoutSentence = (card: TStreamCard) =>
  'type' in card && card.type === 'safety' && isSafetyCard(card) ? { ...card, firstSentence: null } : card;

export async function* mockStreamChat({ text, history = [], state, demo }: TChatRequest, signal?: AbortSignal) {
  const event = (value: TChatEvent) => value;
  const pastTexts = history.filter((item) => item.role === 'user').map((item) => item.text);
  const userTexts = [...pastTexts, text];
  const topic = findTopic(text);
  const concernText = userTexts.findLast((item) => isSafetyTopic(findTopic(item)));
  const prepItems = makePrepItems(userTexts);

  const nextState: ConvState = {
    concernRaised: Boolean(state?.concernRaised || concernText),
    noCall: Boolean(state?.noCall || cannotCall(text)),
    docServiceId: state?.docServiceId ?? (topic === 'documents' ? DOCUMENT_HOUSING_BENEFIT.serviceId : null),
    prepItems,
    summary: prepItems.situationSummary,
  };
  const hasPrep = history.some((item) => item.role === 'assistant' && item.text.startsWith('준비서를 만들었어요'));
  const found = topic && TOPIC_REPLIES[topic](text, { hasDocuments: Boolean(state?.docServiceId), hasPrep });

  const cards: TStreamCard[] = [
    ...(concernText ? [makeSafetyCard(concernText)] : []),
    ...(nextState.docServiceId ? [DOCUMENT_HOUSING_BENEFIT] : []),
    ...(found?.supports ?? []),
  ];
  const isConcern = isSafetyTopic(topic);

  await wait(700, signal);
  yield event({
    type: 'crisis',
    crisis: {
      level: isConcern ? 'concern' : 'none',
      category: isConcern ? 'concern' : null,
      noCall: nextState.noCall,
    },
  });

  const isAiOff = Boolean(demo?.forceLlmFail);
  if (!isAiOff && found?.agent) yield event({ type: 'agent_joined', agent: found.agent });
  yield event({ type: 'cards', cards: isAiOff ? cards : cards.map(withoutSentence) });
  await wait(500, signal);
  if (!isAiOff) yield event({ type: 'cards', cards });

  const { text: reply, ...hint } = found ? { text: found.text, ...found.hint } : talk(text, pastTexts);
  yield event({
    type: 'done',
    reply: isAiOff ? (cards.length > 0 ? AI_OFF_REPLY : NO_REPLY) : reply,
    followupQuestion: null,
    retryHint: isAiOff,
    quickReplies: isAiOff ? [] : (hint.quickReplies ?? []),
    notice: isAiOff ? null : (hint.notice ?? null),
    state: nextState,
    meta: { llmCalls: 0, ms: 0, tokens: null },
  });
}
