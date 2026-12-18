import type { TDocumentCard } from '@/types/card/TChatCard';
import type { TPrepSheet } from '@/types/prep/TPrep';
import { cn } from '@/utils/cn';

import PrepBasics from './prepBasics';
import PrepDocuments from './prepDocuments';
import PrepSupports from './prepSupports';
import PrepTodos from './prepTodos';

type TPrepChartProps = {
  sheet: TPrepSheet;
  documents?: TDocumentCard[];
  isEditing?: boolean;
  onChange?: (sheet: TPrepSheet) => void;
};

export default function PrepChart({ sheet, documents = [], isEditing = false, onChange }: TPrepChartProps) {
  const checked = sheet.checked ?? [];
  const toggle = (name: string) =>
    onChange?.({
      ...sheet,
      checked: checked.includes(name) ? checked.filter((item) => item !== name) : [...checked, name],
    });

  const sectionProps = {
    sheet,
    isEditing,
    onEdit: (patch: Partial<TPrepSheet>) => onChange?.({ ...sheet, ...patch }),
  };
  const checkProps = { checked, onToggle: onChange && toggle };

  return (
    <article className="@container overflow-hidden rounded-xs bg-white text-body text-gray-900">
      <header
        className={cn(
          'flex flex-wrap items-end justify-between gap-x-3 gap-y-0.5 border-b-2 border-gray-900 px-3',
          'pt-3 pb-2.5 sm:px-4',
        )}
      >
        <h3 className="text-title-lg font-bold">상담 신청 준비서</h3>
        <p className="text-caption font-semibold whitespace-nowrap tabular-nums">작성일 {sheet.writtenAt}</p>
      </header>

      <PrepBasics {...sectionProps} />
      {sheet.supports.length > 0 && <PrepSupports {...sectionProps} {...checkProps} />}
      {documents.map((card) => (
        <PrepDocuments key={card.id} card={card} isReadOnly={!onChange} />
      ))}
      <PrepTodos {...sectionProps} {...checkProps} />
    </article>
  );
}
