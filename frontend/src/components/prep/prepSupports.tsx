import type { TPrepSheet, TPrepSupport } from '@/types/prep/TPrep';
import { cn } from '@/utils/cn';

import { SECTION_TITLE, TABLE } from './prepStyles';
import PrepSupportRow from './prepSupportRow';

const HEAD = 'px-3 py-2 font-semibold whitespace-nowrap';

type TPrepSupportsProps = {
  sheet: TPrepSheet;
  checked: string[];
  isEditing: boolean;
  onEdit: (patch: Partial<TPrepSheet>) => void;
  onToggle?: (name: string) => void;
};

export default function PrepSupports({ sheet, checked, isEditing, onEdit, onToggle }: TPrepSupportsProps) {
  const updateQuestion = (target: TPrepSupport, question: string) =>
    onEdit({ supports: sheet.supports.map((support) => (support === target ? { ...support, question } : support)) });

  return (
    <table className={TABLE}>
      <caption className={SECTION_TITLE}>확인해 볼 지원</caption>
      <thead>
        <tr className="border-y border-gray-200 bg-pea-50 text-left text-caption">
          <th className={cn(HEAD, 'whitespace-normal sm:px-4')}>지원 이름</th>
          <th className={cn(HEAD, '@max-2xs:hidden')}>전화</th>
          <th className={cn(HEAD, '@max-2xs:px-1')}>물어볼 것</th>
          <th className={cn(HEAD, 'text-center @max-2xs:px-1')}>확인</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-gray-200">
        {sheet.supports.map((support) => (
          <PrepSupportRow
            key={support.name}
            support={support}
            isChecked={checked.includes(support.name)}
            isEditing={isEditing}
            onQuestionChange={(question) => updateQuestion(support, question)}
            onToggle={onToggle && (() => onToggle(support.name))}
          />
        ))}
      </tbody>
    </table>
  );
}
