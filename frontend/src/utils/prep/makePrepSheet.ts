import type { ConvState } from '@/types/api';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TPrepSheet, TPrepSupport } from '@/types/prep/TPrep';
import { isDocumentCard } from '@/utils/card/isDocumentCard';
import { isSafetyCard } from '@/utils/card/isSafetyCard';

import { today } from './today';

const findQuestion = (nextAction: string) => nextAction.match(/에\s(.+)\s물어보기$/)?.[1] ?? '내가 지원 대상인지';

const toSupports = (card: TChatCard, noCall: boolean): TPrepSupport[] => {
  if (isDocumentCard(card)) return [];
  if (!isSafetyCard(card)) {
    if (!card.contact) return [];
    return [{ name: card.title, phone: card.contact.phone, question: findQuestion(card.nextAction) }];
  }
  const call = noCall ? undefined : card.channels.find((channel) => channel.kind === 'call');
  return call?.phone ? [{ name: call.name, phone: call.phone, question: '어떤 도움이 있는지' }] : [];
};

export const makePrepSheet = (
  { prepItems, noCall }: ConvState,
  cards: TChatCard[],
  { editedSentence, isSentenceSkipped }: { editedSentence: string | null; isSentenceSkipped: boolean },
): TPrepSheet => {
  const { situationSummary, questions } = prepItems;
  const firstSentence = isSentenceSkipped ? null : (editedSentence ?? cards.find(isSafetyCard)?.firstSentence);
  const request =
    questions.length > 0 ? `${questions.join(', ')} 알고 싶어요.` : '제가 확인해 볼 수 있는 도움이 있는지 알고 싶어요.';

  return {
    writtenAt: today(),
    situation: situationSummary
      .split(/\.\s+|\n/)
      .map((line) => line.trim().replace(/\.$/, ''))
      .filter(Boolean),
    script: firstSentence || request,
    supports: cards.flatMap((card) => toSupports(card, noCall)),
    todos: [
      ...questions.map((question) => (question.endsWith('지') ? `${question} 물어보기` : question)),
      cards.some(isDocumentCard) ? '더 필요한 서류가 있는지 물어보기' : '필요한 서류 물어보기',
      '방문할 수 있는 시간 정하기',
    ],
  };
};
