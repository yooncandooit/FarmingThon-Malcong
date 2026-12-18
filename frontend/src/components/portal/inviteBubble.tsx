import { ArrowRight } from 'lucide-react';

import { cn } from '@/utils/cn';

export default function InviteBubble() {
  return (
    <span
      className={cn(
        'relative mr-2 mb-1 flex animate-bob flex-col gap-2.5 rounded-lg border-2 border-pea-400',
        'bg-white px-4 py-3.5 shadow-float max-sm:px-3 max-sm:py-3',
      )}
    >
      <span className="text-body-lg font-bold max-sm:text-body">
        생활비가 모자라신가요?
        <br />
        상황을 이야기해주세요.
      </span>
      <span
        className={cn(
          'inline-flex items-center justify-center gap-1 rounded-full bg-pea-400 px-3 py-1.5',
          'text-caption font-bold group-hover:bg-pea-500',
        )}
      >
        말콩에게 내 상황 말하기
        <ArrowRight
          size={15}
          aria-hidden
          className="shrink-0 transition-transform group-hover:translate-x-1 max-2xs:hidden"
        />
      </span>
      <span
        aria-hidden
        className="absolute -right-2 bottom-5 size-3.5 rotate-45 border-t-2 border-r-2 border-pea-400 bg-white"
      />
    </span>
  );
}
