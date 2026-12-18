import type { TMalkongMood } from '@/types/character/TMalkong';

export const FROM_FEET = { transformBox: 'view-box', transformOrigin: '60px 109px' } as const;
export const HOP = 'animate-mk-hop';

export const GESTURES: Partial<Record<TMalkongMood, string>> = {
  listening: 'animate-mk-nod',
  thinking: 'animate-mk-ponder',
  empathy: 'animate-mk-nod',
  worried: 'animate-mk-droop',
  sad: 'animate-mk-droop',
  comfort: 'animate-mk-rock',
  encourage: 'animate-mk-nod',
  relief: 'animate-mk-droop',
  cheer: HOP,
};

export const SHEET_MOODS: TMalkongMood[] = [
  'idle',
  'listening',
  'thinking',
  'empathy',
  'worried',
  'sad',
  'comfort',
  'encourage',
  'relief',
  'cheer',
];

export type TPart = 'body' | 'sprout' | 'blink' | 'left' | 'right' | 'talk' | 'extra';
export const SHEET_PARTS: TPart[] = ['body', 'sprout', 'blink', 'left', 'right', 'talk', 'extra'];

export const SPROUT_ROOTS: Record<TMalkongMood, [x: number, y: number]> = {
  idle: [59.8, 32.7],
  listening: [51.3, 33.3],
  thinking: [66.0, 32.9],
  empathy: [49.9, 34.0],
  worried: [59.8, 33.1],
  sad: [65.0, 33.6],
  comfort: [52.7, 33.1],
  encourage: [59.8, 32.7],
  relief: [59.8, 33.0],
  cheer: [59.8, 32.7],
};
