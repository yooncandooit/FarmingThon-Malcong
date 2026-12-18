import type { PrepItems } from '@/types/api';

import { findTopic, type TTopic } from './mockTopics';

const COUNSEL_QUESTION = '어떤 상담과 도움을 받을 수 있는지';

const PREP_NOTES: Partial<Record<TTopic, { note: string; question: string }>> = {
  rent: { note: '월세가 부담됨', question: '월세 지원을 받을 수 있는지' },
  documents: { note: '주거급여 신청을 준비하고 있음', question: '주거급여를 신청할 수 있는지' },
  money: { note: '생활비가 부족함', question: '생계비 지원을 받을 수 있는지' },
  job: { note: '일이 줄어 수입이 적어짐', question: '생계비 지원을 받을 수 있는지' },
  housing: { note: '지낼 곳이 걱정됨', question: '지낼 곳을 지원받을 수 있는지' },
  threat: { note: '협박을 받음', question: COUNSEL_QUESTION },
  control: { note: '카드나 돈을 쓰지 못하게 막음', question: COUNSEL_QUESTION },
  stalking: { note: '원하지 않는데 계속 찾아옴', question: COUNSEL_QUESTION },
  anger: { note: '자꾸 화를 내서 겁이 남', question: COUNSEL_QUESTION },
  isolation: { note: '만나는 사람이나 연락을 막음', question: COUNSEL_QUESTION },
  physical: { note: '때리거나 물건을 던진 일이 있음', question: COUNSEL_QUESTION },
  sexual: { note: '원하지 않는 일을 겪음', question: COUNSEL_QUESTION },
  medical: { note: '병원비가 걱정됨', question: '의료비 지원을 받을 수 있는지' },
};

const unique = (values: string[]) => [...new Set(values)];

export const makePrepItems = (userTexts: string[]): PrepItems => {
  const found = userTexts.flatMap((text) => [/월세/.test(text) ? 'rent' : undefined, findTopic(text)] as const);
  const notes = [...new Set(found)].flatMap((topic) => (topic && PREP_NOTES[topic]) ?? []);

  return {
    situationSummary: unique(notes.map(({ note }) => note)).join('. '),
    questions: unique(notes.map(({ question }) => question)),
  };
};
