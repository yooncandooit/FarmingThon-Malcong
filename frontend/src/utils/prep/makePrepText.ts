import { DOCUMENT_GUIDES } from '@/constants/documentGuide';
import type { TDocumentCard } from '@/types/card/TChatCard';
import type { TPrepSheet } from '@/types/prep/TPrep';

const toSection = (title: string, lines: string[]) =>
  lines.length > 0 ? [[title, ...lines.map((line) => `- ${line}`)].join('\n')] : [];

export const makePrepText = (sheet: TPrepSheet, documents: TDocumentCard[]) =>
  [
    `상담 신청 준비서\n작성일 ${sheet.writtenAt}`,
    ...toSection('지금 상황', sheet.situation),
    ...(sheet.script.trim() ? [`할 말\n${sheet.script.trim()}`] : []),
    ...toSection(
      '확인해 볼 지원',
      sheet.supports.map(({ name, phone, question }) => `${name}, 전화 ${phone}, 물어볼 것: ${question}`),
    ),
    ...documents.flatMap((card) =>
      toSection(
        `${card.serviceName} 신청할 때 가져갈 서류`,
        card.bringDocs.filter((doc) => !DOCUMENT_GUIDES[doc.name]?.isOnRequest).map((doc) => doc.name),
      ),
    ),
    ...toSection('챙길 것', sheet.todos),
  ].join('\n\n');
