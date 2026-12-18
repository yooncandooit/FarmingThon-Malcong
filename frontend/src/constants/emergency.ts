export const EMERGENCY_CONTACTS = {
  POLICE: { number: '112', href: 'tel:112', label: '112 전화', description: '바로 도움을 요청해요' },
  POLICE_TEXT: { number: '112', href: 'sms:112', label: '112 문자', description: '말하기 어려울 때' },
  FIRE: { number: '119', href: 'tel:119', label: '119 전화', description: '화재를 신고해요' },
  FIRE_TEXT: { number: '119', href: 'sms:119', label: '119 문자', description: '말하기 어려울 때' },
  WOMEN_HOTLINE: {
    number: '1366',
    href: 'tel:1366',
    label: '1366 상담',
    description: '24시간 365일 상담할 수 있어요.',
  },
  LIFE_HOTLINE: {
    number: '109',
    href: 'tel:109',
    label: '109 상담',
    description: '마음이 힘들 때 24시간 이야기할 수 있어요.',
  },
} as const;

export type TEmergencyContactKey = keyof typeof EMERGENCY_CONTACTS;

export type TCrisisKind = 'danger' | 'arson' | 'fire' | 'selfharm';

export const emergencyKindForCategory = (category: string | null): TCrisisKind => {
  switch (category) {
    case 'arson':
    case 'fire':
      return category;
    case 'self_harm':
      return 'selfharm';
    default:
      return 'danger';
  }
};
