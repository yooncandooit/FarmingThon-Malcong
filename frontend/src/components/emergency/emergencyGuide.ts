import { HeartHandshake, ShieldAlert } from 'lucide-react';

import type { TCrisisKind, TEmergencyContactKey } from '@/constants/emergency';

const DANGER_GUIDE = {
  title: '지금 안전이 가장 중요해요',
  description: '위험하다고 느끼면 바로 도움을 요청하세요.',
  Icon: ShieldAlert,
};

export const GUIDE = {
  danger: DANGER_GUIDE,
  arson: DANGER_GUIDE,
  fire: {
    title: '화재 신고',
    description: '119에 화재 상황을 알릴 수 있어요.',
    Icon: ShieldAlert,
  },
  selfharm: {
    title: '혼자 견디지 않아도 돼요',
    description: '지금 바로 사람과 이야기할 수 있는 곳이에요.',
    Icon: HeartHandshake,
  },
} as const;

export const PRIMARY_CONTACTS: Record<TCrisisKind, TEmergencyContactKey[]> = {
  danger: ['POLICE', 'POLICE_TEXT'],
  arson: ['POLICE', 'POLICE_TEXT'],
  fire: ['FIRE', 'FIRE_TEXT'],
  selfharm: ['LIFE_HOTLINE'],
};
