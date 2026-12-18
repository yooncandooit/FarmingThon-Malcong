import type { TDocumentCard } from '@/types/card/TChatCard';

const doc = (name: string, note: string | null = null) => ({ name, issueUrl: null, note });

export const DOCUMENT_HOUSING_BENEFIT: TDocumentCard = {
  type: 'document',
  id: 'document:WLF00003201',
  serviceId: 'WLF00003201',
  serviceName: '주거급여',
  bringDocs: [
    doc('신분증'),
    doc('임대차계약서 사본'),
    doc('통장 사본'),
    doc('소득금액증명', '소득을 더 확인해야 할 때'),
    doc('고용임금확인서', '직장 건강보험에 들어 있지 않을 때'),
    doc('가족관계증명서', '가족 관계를 확인해야 할 때'),
  ],
  writeDocs: [
    doc('사회보장급여 신청서'),
    doc('소득 재산 신고서', '소득, 예금, 빚을 적어요. 미리 떠올려 두면 빨라요.'),
    doc('금융정보 등 제공 동의서', '서명이 필요해요.'),
  ],
  applyRoute:
    '주민등록 주소지의 동 주민센터에 방문해서 신청해요. 온라인은 복지로에서 하고, ' +
    '공동인증서 같은 인증 수단이 필요해요.',
  applyUrl:
    'https://www.bokjiro.go.kr/ssis-tbu/twataa/wlfareInfo/moveTWAT52011M.do?wlfareInfoId=WLF00003201&wlfareInfoReldBztpCd=01',
  center: null,
  notice: '상황에 따라 더 필요할 수 있어요. 최종 확인: 주민센터',
  verifyAt: '주소지 동 주민센터',
  source: { name: '서울주거포털, 한국토지주택공사', checkedAt: '2026-12-18' },
};
