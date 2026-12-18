'use client';

import { ChevronDown, ChevronRight, ChevronUp } from 'lucide-react';

import Card from '@/components/common/display/card';
import Chip from '@/components/common/feedback/chip';
import { PRIORITY_LABEL } from '@/constants/card';
import useFirstSentence from '@/hooks/card/useFirstSentence';
import { useSessionStore } from '@/stores/sessionStore';
import type { TSafetyCard } from '@/types/card/TChatCard';
import { cn } from '@/utils/cn';

type TSafetyCardPreviewProps = { card: TSafetyCard; onOpen: (card: TSafetyCard) => void };

export default function SafetyCardPreview({ card, onOpen }: TSafetyCardPreviewProps) {
  const { sentence, isPreparing, isSkipped } = useFirstSentence(card);
  const { isSafetyFolded: isFolded, foldSafety } = useSessionStore();

  const getNotice = () => {
    if (isSkipped) return '문장 없이 채팅만 열 수 있어요.';
    if (isPreparing) return '처음 보낼 문장을 준비하고 있어요.';
    return sentence ? '처음 보낼 문장도 준비해 두었어요.' : '처음 보낼 문장은 직접 적을 수 있어요.';
  };

  return (
    <Card tone="priority" className="flex flex-col gap-2 p-4 text-gray-900">
      <div className="flex items-start justify-between gap-2">
        <div className="flex min-w-0 flex-col items-start gap-2">
          {!isFolded && <Chip tone="pea">{PRIORITY_LABEL}</Chip>}
          <h3 className="text-title font-bold">{card.title}</h3>
        </div>
        <button
          type="button"
          onClick={() => foldSafety(!isFolded)}
          className={cn(
            '-my-2 -mr-2 inline-flex h-10 shrink-0 items-center gap-1 rounded-full px-3 text-body',
            'font-medium hover:bg-pea-50',
          )}
        >
          {isFolded ? '펼치기' : '접기'}
          {isFolded ? <ChevronDown size={18} aria-hidden /> : <ChevronUp size={18} aria-hidden />}
        </button>
      </div>
      {!isFolded && (
        <>
          <p className="text-body">전화하지 않고 글로 상담할 수 있어요. {getNotice()}</p>
          {sentence && !isSkipped && <p className="w-full rounded-md bg-pea-50 px-3 py-2.5 text-body">“{sentence}”</p>}
          <button
            type="button"
            onClick={() => onOpen(card)}
            className={cn(
              'flex min-h-12 w-full items-center justify-between gap-2 rounded-md bg-pea-400 px-4 py-2',
              'text-left text-body-lg font-semibold hover:bg-pea-500',
            )}
          >
            문장 확인하고 시작하기
            <ChevronRight size={20} aria-hidden className="shrink-0" />
          </button>
        </>
      )}
    </Card>
  );
}
