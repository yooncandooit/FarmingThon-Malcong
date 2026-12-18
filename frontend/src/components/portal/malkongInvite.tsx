'use client';

import { X } from 'lucide-react';
import Image from 'next/image';
import Link from 'next/link';
import { useState } from 'react';

import malkong from '@/assets/character/malkong.png';
import { BENEFIT_SUMMARY } from '@/constants/housingBenefit';
import { useSessionStore } from '@/stores/sessionStore';
import { cn } from '@/utils/cn';

import InviteBubble from './inviteBubble';

export default function MalkongInvite() {
  const [isBubbleOpen, setIsBubbleOpen] = useState(true);

  return (
    <div className="pointer-events-auto relative animate-fade-in-up">
      <Link
        href="/chat"
        onNavigate={() => useSessionStore.getState().setEntryService(BENEFIT_SUMMARY.serviceId)}
        aria-label={isBubbleOpen ? undefined : '말콩에게 내 상황 말하기'}
        className="group flex items-end rounded-lg"
      >
        {isBubbleOpen && <InviteBubble />}
        <Image src={malkong} alt="" unoptimized className="size-16 shrink-0 max-sm:size-14" />
      </Link>
      {isBubbleOpen && (
        <button
          type="button"
          aria-label="말풍선 닫기"
          onClick={() => setIsBubbleOpen(false)}
          className={cn(
            'absolute -top-3 -left-3 inline-flex size-7 items-center justify-center rounded-full border',
            'border-gray-200 bg-white shadow-float hover:bg-gray-50',
          )}
        >
          <X size={15} aria-hidden />
        </button>
      )}
    </div>
  );
}
