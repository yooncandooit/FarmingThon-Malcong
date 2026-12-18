'use client';

import { ChevronRight } from 'lucide-react';

import Checkbox from '@/components/common/inputs/checkbox';
import useDocumentChecklist from '@/hooks/card/useDocumentChecklist';
import type { TDocumentCard } from '@/types/card/TChatCard';
import { cn } from '@/utils/cn';

import DocumentChart from './documentChart';
import DocumentChartSection from './documentChartSection';

type TDocumentCardPreviewProps = { card: TDocumentCard; onOpen: (card: TDocumentCard) => void };

export default function DocumentCardPreview({ card, onOpen }: TDocumentCardPreviewProps) {
  const { required, readyCount, isChecked, toggle } = useDocumentChecklist(card);

  return (
    <DocumentChart
      title={`${card.serviceName} 신청 서류`}
      progress={`${required.length}개 중 ${readyCount}개 챙겼어요`}
    >
      <DocumentChartSection title="가져갈 서류">
        <ul className="divide-y divide-gray-200">
          {required.map((doc) => (
            <li key={doc.name} className="px-3 py-1 sm:px-4">
              <Checkbox label={doc.name} isChecked={isChecked(doc.name)} onToggle={() => toggle(doc.name)} />
            </li>
          ))}
        </ul>
      </DocumentChartSection>
      <div className="border-t border-gray-200 p-3">
        <button
          type="button"
          onClick={() => onOpen(card)}
          className={cn(
            'flex min-h-12 w-full items-center justify-between gap-2 rounded-md bg-pea-400 px-4 py-2',
            'text-left text-body-lg font-semibold text-gray-900 hover:bg-pea-500',
          )}
        >
          발급 방법과 신청하는 곳 보기
          <ChevronRight size={20} aria-hidden className="shrink-0" />
        </button>
      </div>
    </DocumentChart>
  );
}
