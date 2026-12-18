import sheet from '@/assets/character/malkong.webp';
import type { TMalkongMood } from '@/types/character/TMalkong';

import { SHEET_MOODS, SHEET_PARTS, type TPart } from './moods';

const CELL = 120;

export default function Layer({ mood, part }: { mood: TMalkongMood; part: TPart }) {
  const x = SHEET_MOODS.indexOf(mood) * CELL;
  const y = SHEET_PARTS.indexOf(part) * CELL;
  return (
    <svg width={CELL} height={CELL} viewBox={`${x} ${y} ${CELL} ${CELL}`}>
      <image href={sheet.src} width={SHEET_MOODS.length * CELL} height={SHEET_PARTS.length * CELL} />
    </svg>
  );
}
