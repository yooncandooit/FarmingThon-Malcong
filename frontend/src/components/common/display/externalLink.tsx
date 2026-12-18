import { ExternalLink as ExternalLinkIcon } from 'lucide-react';

import { cn } from '@/utils/cn';

export default function ExternalLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className={cn(
        'inline-flex min-h-10 items-center gap-1.5 rounded-full border border-pea-500 bg-white px-3.5',
        'text-body font-semibold text-gray-900 hover:bg-pea-50',
      )}
    >
      {children}
      <ExternalLinkIcon size={14} aria-hidden className="shrink-0" />
      <span className="sr-only">새 창</span>
    </a>
  );
}
