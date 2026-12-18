import { FIRST_SENTENCE_FALLBACK, FIRST_SENTENCE_FALLBACK_PLAIN } from '@/constants/chat';
import type { TSafetyCard } from '@/types/card/TChatCard';

const CHANNELS: TSafetyCard['channels'] = [
  {
    kind: 'chat',
    name: '1366 공식 채팅 열기',
    phone: null,
    url: 'https://women1366.kr/?menuno=229',
    hours: '365일 24시간',
  },
  { kind: 'sms', name: '112 문자로 도움 요청하기', phone: '112', url: null, hours: null },
  { kind: 'call', name: '1366 전화', phone: '1366', url: null, hours: '24시간' },
];

const FORBIDDEN = /(폭력|학대|피해)/;
const MAX_LENGTH = 150;

const ABOUT_CALL = /전화|통화|옆방|옆에\s*있|소리\s*내면/;
export const cannotCall = (message: string) =>
  /(전화|통화).*(못|어려|힘들|안\s*돼)|옆방|옆에\s*있|소리\s*내면/.test(message);

const makeFirstSentence = (message: string) => {
  const said = message
    .split(/(?<=[.!?])\s+/)
    .filter((sentence) => !ABOUT_CALL.test(sentence))
    .join(' ')
    .replace(/^(근데|그런데)\s*/, '')
    .trim();
  const request = cannotCall(message)
    ? '이 상황에 대해 상담받고 싶은데 지금은 전화하기 어려워요.'
    : '이 상황에 대해 상담받고 싶어요.';
  const sentence = `${said}${/[.!?]$/.test(said) ? '' : '.'} ${request}`;
  return !said || FORBIDDEN.test(sentence) || sentence.length > MAX_LENGTH ? null : sentence;
};

export const makeSafetyCard = (message: string): TSafetyCard => {
  const sentence = makeFirstSentence(message);
  return {
    type: 'safety',
    id: 'safety',
    title: '통화 없이 전문상담 시작하기',
    channels: CHANNELS,
    firstSentence: sentence ?? (cannotCall(message) ? FIRST_SENTENCE_FALLBACK : FIRST_SENTENCE_FALLBACK_PLAIN),
    firstSentenceIsFallback: sentence === null,
    source: { name: '한국여성인권진흥원, 성평등가족부', checkedAt: '2026-12-18' },
  };
};
