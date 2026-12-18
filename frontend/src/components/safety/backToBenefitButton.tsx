import { ArrowLeft } from 'lucide-react';
import Link from 'next/link';

import { cn } from '@/utils/cn';

export default function BackToBenefitButton({ onAskLeave }: { onAskLeave?: () => void }) {
  return (
    <Link
      href="/"
      replace
      onClick={(event) => {
        if (!onAskLeave) return;
        event.preventDefault();
        onAskLeave();
      }}
      aria-label="주거급여 페이지로 돌아가기"
      title="주거급여 페이지로 돌아가기"
      className={cn(
        'inline-flex size-10 shrink-0 items-center justify-center rounded-full bg-white text-gray-900',
        'ring-1 ring-gray-300 sheet-open:invisible sheet-open:max-sm:hidden hover:bg-gray-50',
        'max-sm:size-toggle',
      )}
    >
      <ArrowLeft size={20} aria-hidden />
    </Link>
  );
}
