import type { THelpCard } from '@/types/card/THelpCard';

const SSIS = { name: '한국사회보장정보원', checkedAt: '2026-12-10' };
const SEOUL = { name: '서울 열린데이터광장', checkedAt: '2026-12-10' };

export const CARD_EMERGENCY_LIVELIHOOD: THelpCard = {
  id: 'emergency-livelihood',
  kind: 'support',
  serviceId: 'WLF00003180',
  title: '긴급복지 생계지원',
  summary: '갑자기 생계가 어려워진 가구에 생계비를 지원해요.',
  nextAction: '129에 지원 대상인지 물어보기',
  contact: { name: '보건복지상담센터', phone: '129' },
  reason: '“생활비가 없어요”라는 말을 듣고 생계 지원을 찾았어요.',
  verifyAt: '주소지 읍면동 행정복지센터',
  source: SSIS,
};

export const CARD_YOUTH_RENT: THelpCard = {
  id: 'youth-rent',
  kind: 'support',
  serviceId: 'WLF00004661',
  title: '청년월세 지원',
  summary: '청년에게 월세를 달마다 최대 20만 원까지 지원해요. 2026년 신규 신청은 5월 29일에 끝났어요.',
  nextAction: '1599-0001에 다음 신청 기간 물어보기',
  contact: { name: '국토교통부 청년주거정책과', phone: '1599-0001' },
  verifyAt: '주소지 동 주민센터',
  source: { name: '복지로', checkedAt: '2026-12-18' },
};

export const CARD_WELFARE_CENTER: THelpCard = {
  id: 'welfare-center',
  kind: 'place',
  title: '가까운 종합사회복지관',
  nextAction: '지도에서 위치 확인하기',
  distanceKm: 1.2,
  location: { lat: 37.5663, lng: 126.9779 },
  verifyAt: '해당 복지관',
  source: SEOUL,
};

export const CARD_FREE_LEGAL: THelpCard = {
  id: 'free-legal',
  kind: 'support',
  title: '무료 법률지원',
  nextAction: '132에 상담 예약 물어보기',
  contact: { name: '대한법률구조공단', phone: '132' },
  verifyAt: '대한법률구조공단',
  source: SSIS,
};

export const CARD_LIVELIHOOD_BENEFIT: THelpCard = {
  id: 'livelihood-benefit',
  kind: 'support',
  serviceId: 'WLF00001132',
  title: '생계급여(맞춤형 급여)',
  summary: '생활이 어려운 가구에 생계비를 지원해요.',
  nextAction: '129에 지원 대상인지 물어보기',
  contact: { name: '보건복지상담센터', phone: '129' },
  verifyAt: '주소지 읍면동 행정복지센터',
  source: SSIS,
};

export const CARD_HOUSING_BENEFIT: THelpCard = {
  id: 'housing-benefit',
  kind: 'support',
  serviceId: 'WLF00003201',
  title: '주거급여(맞춤형 급여)',
  summary: '생활이 어려운 가구의 주거비 부담을 덜어 줘요.',
  nextAction: '1600-0777에 지원 대상인지 물어보기',
  contact: { name: '주거급여 콜센터', phone: '1600-0777' },
  verifyAt: '주소지 읍면동 행정복지센터',
  source: SSIS,
};

export const CARD_EMERGENCY_HOUSING: THelpCard = {
  id: 'emergency-housing',
  kind: 'support',
  serviceId: 'WLF00000917',
  title: '긴급복지 주거지원',
  summary: '갑자기 지낼 곳이 어려워진 가구를 일시적으로 지원해요.',
  nextAction: '129에 지원 대상인지 물어보기',
  contact: { name: '보건복지상담센터', phone: '129' },
  verifyAt: '주소지 읍면동 행정복지센터',
  source: SSIS,
};

export const CARD_EMERGENCY_MEDICAL: THelpCard = {
  id: 'emergency-medical',
  kind: 'support',
  serviceId: 'WLF00003179',
  title: '긴급복지 의료지원',
  summary: '수술이나 입원이 필요한데 의료비를 감당하기 어려운 사람에게 의료비를 지원해요.',
  nextAction: '129에 지원 대상인지 물어보기',
  contact: { name: '보건복지상담센터', phone: '129' },
  verifyAt: '주소지 읍면동 행정복지센터',
  source: SSIS,
};

export const CARD_RECOVERY_MEDICAL: THelpCard = {
  id: 'recovery-medical',
  kind: 'support',
  serviceId: 'WLF00001105',
  title: '치료회복 프로그램과 의료비 지원',
  summary: '몸과 마음의 회복을 돕는 프로그램과 의료비를 지원해요.',
  nextAction: '1366에 치료 지원을 받을 수 있는지 물어보기',
  contact: { name: '여성긴급전화', phone: '1366' },
  verifyAt: '1366',
  source: SSIS,
};

export const CARD_SUPPORT_CONNECT: THelpCard = {
  id: 'support-connect',
  kind: 'support',
  serviceId: 'WLF00001166',
  title: '상담, 의료, 법률, 보호 지원',
  summary: '상담, 의료, 법률, 보호 같은 도움을 한곳에서 연결받을 수 있어요.',
  nextAction: '1366에 어떤 도움을 받을 수 있는지 물어보기',
  contact: { name: '여성긴급전화', phone: '1366' },
  verifyAt: '1366',
  source: SSIS,
};
