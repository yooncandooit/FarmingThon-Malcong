'use client';

import { ChevronDown } from 'lucide-react';
import { useState } from 'react';

export default function HelpCardReason({ reason }: { reason: string }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div>
      <button
        type="button"
        aria-expanded={isOpen}
        onClick={() => setIsOpen((prev) => !prev)}
        className="inline-flex items-center gap-1 text-caption font-semibold text-gray-900"
      >
        왜 이 안내가 나왔나요?
        <ChevronDown size={14} aria-hidden className={isOpen ? 'rotate-180' : undefined} />
      </button>
      {isOpen && <p className="mt-1.5 text-body text-gray-900">{reason}</p>}
    </div>
  );
}
