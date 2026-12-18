'use client';

import { Maximize2 } from 'lucide-react';

import useSessionDocuments from '@/hooks/card/useSessionDocuments';
import type { TPrepSheet } from '@/types/prep/TPrep';
import { cn } from '@/utils/cn';

import Clipboard from './clipboard';
import PrepChart from './prepChart';

export default function PrepPreview({ sheet, onOpen }: { sheet: TPrepSheet; onOpen: () => void }) {
  const documents = useSessionDocuments();

  return (
    <div className="relative w-60 max-w-full overflow-hidden rounded-lg border border-gray-200 bg-pea-50">
      <div aria-hidden inert className="h-64 overflow-hidden">
        <div className="w-120 p-6 pt-5 [zoom:0.5]">
          <Clipboard>
            <PrepChart sheet={sheet} documents={documents} />
          </Clipboard>
        </div>
      </div>
      <p
        className={cn(
          'flex items-center justify-between border-t border-gray-200 bg-white px-3.5 py-2.5 text-body',
          'font-bold text-gray-900',
        )}
      >
        상담 신청 준비서
        <Maximize2 size={16} aria-hidden />
      </p>
      <button
        type="button"
        onClick={onOpen}
        aria-label="상담 신청 준비서 크게 보기"
        className="absolute inset-0 rounded-lg"
      />
    </div>
  );
}
