import { cn } from '@/utils/cn';

export default function MapPin({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 30" aria-hidden className={cn('w-auto drop-shadow-sm', className)}>
      <path
        d="M12 29C12 29 22.5 18.5 22.5 11.5a10.5 10.5 0 0 0-21 0C1.5 18.5 12 29 12 29Z"
        className="fill-pea-400 stroke-pea-700"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
      <circle cx="12" cy="11.5" r="4" className="fill-white stroke-pea-700" strokeWidth="1.5" />
    </svg>
  );
}
