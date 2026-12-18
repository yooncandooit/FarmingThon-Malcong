import { useId } from 'react';

export default function Clip({ className }: { className?: string }) {
  const uid = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const id = (name: string) => `clip-${uid}-${name}`;
  const url = (name: string) => `url(#${id(name)})`;

  return (
    <svg viewBox="0 0 200 88" aria-hidden className={className}>
      <defs>
        <linearGradient id={id('metal')} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="0.35" stopColor="#dfe3e6" />
          <stop offset="0.72" stopColor="#b3bac0" />
          <stop offset="1" stopColor="#d3d8dc" />
        </linearGradient>
        <linearGradient id={id('lip')} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f6f8f9" />
          <stop offset="0.5" stopColor="#c3c9ce" />
          <stop offset="1" stopColor="#8e969d" />
        </linearGradient>
        <filter id={id('blur')} x="-20%" y="-200%" width="140%" height="500%">
          <feGaussianBlur stdDeviation="3" />
        </filter>
      </defs>

      <rect x="16" y="72" width="168" height="10" rx="5" fill="#54300f" opacity="0.35" filter={url('blur')} />

      <path
        fillRule="evenodd"
        d={
          'M100 3 C116 3 127 13 129 26 C130 33 135 36 144 36 L166 36 C175 36 180 41 181 49 L184 70 L16 ' +
          '70 L19 49 C20 41 25 36 34 36 L56 36 C65 36 70 33 71 26 C73 13 84 3 100 3 Z M100 13 A9.5 9.5 ' +
          '0 1 0 100 32 A9.5 9.5 0 1 0 100 13 Z'
        }
        fill={url('metal')}
        stroke="#8e969d"
        strokeWidth="1"
      />
      <path d="M32 41 L168 41" stroke="#ffffff" strokeWidth="2.5" strokeLinecap="round" opacity="0.85" />

      <rect x="10" y="64" width="180" height="14" rx="7" fill={url('lip')} stroke="#8e969d" strokeWidth="1" />
      <path d="M20 68 L180 68" stroke="#ffffff" strokeWidth="2" strokeLinecap="round" opacity="0.8" />

      {[46, 154].map((cx) => (
        <g key={cx}>
          <circle cx={cx} cy="53" r="5" fill={url('lip')} stroke="#8e969d" strokeWidth="1" />
          <circle cx={cx - 1.4} cy="51.4" r="1.4" fill="#ffffff" opacity="0.9" />
        </g>
      ))}
    </svg>
  );
}
