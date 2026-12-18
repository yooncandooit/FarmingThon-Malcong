import { useId } from 'react';
import { preload } from 'react-dom';

import sheet from '@/assets/character/malkong.webp';
import type { TMalkongMood } from '@/types/character/TMalkong';
import { cn } from '@/utils/cn';

import Layer from './parts/layer';
import LiveFace from './parts/liveFace';
import { FROM_FEET, GESTURES, HOP, SPROUT_ROOTS } from './parts/moods';

type TMalkongProps = {
  mood?: TMalkongMood;
  size?: number;
  className?: string;
  live?: boolean;
  talkKey?: string;
};

export default function Malkong({ mood = 'idle', size = 40, className, live = false, talkKey }: TMalkongProps) {
  preload(sheet.src, { as: 'image' });

  const groundId = `mk-${useId().replace(/[^a-zA-Z0-9_-]/g, '')}-ground`;

  const gesture = GESTURES[mood];
  const [rootX, rootY] = SPROUT_ROOTS[mood];
  const shadowMotion = gesture === HOP ? 'animate-mk-shadow-hop' : 'animate-shadow-breathe';

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      role="img"
      aria-label="말콩"
      className={cn('shrink-0 overflow-visible', className)}
    >
      <radialGradient id={groundId}>
        <stop offset="0.3" stopColor="#4c6a1c" stopOpacity="0.48" />
        <stop offset="1" stopColor="#4c6a1c" stopOpacity="0" />
      </radialGradient>

      <ellipse
        cx="60"
        cy="108"
        rx="35"
        ry="7.5"
        fill={`url(#${groundId})`}
        className={live ? shadowMotion : undefined}
        style={{ transformBox: 'fill-box', transformOrigin: 'center' }}
      />

      <g className={live ? gesture : undefined} style={FROM_FEET}>
        <g className={live ? 'animate-breathe' : undefined} style={FROM_FEET}>
          <g className={live ? 'animate-mk-sprout' : undefined} style={{ transformOrigin: `${rootX}px ${rootY}px` }}>
            <Layer mood={mood} part="sprout" />
          </g>
          <Layer mood={mood} part="body" />
          {live && <LiveFace mood={mood} talkKey={talkKey} />}
        </g>
      </g>

      <g className={live ? 'animate-bob' : undefined}>
        <Layer mood={mood} part="extra" />
      </g>
    </svg>
  );
}
