import type { TPrepSupport } from '@/types/prep/TPrep';
import { cn } from '@/utils/cn';

import PrepCheckBox from './prepCheckBox';
import PrepEditField from './prepEditField';
import { CELL } from './prepStyles';

type TPrepSupportRowProps = {
  support: TPrepSupport;
  isChecked: boolean;
  isEditing: boolean;
  onQuestionChange: (question: string) => void;
  onToggle?: () => void;
};

export default function PrepSupportRow({
  support,
  isChecked,
  isEditing,
  onQuestionChange,
  onToggle,
}: TPrepSupportRowProps) {
  const { name, phone, question } = support;

  return (
    <tr>
      <td className={cn(CELL, 'font-semibold wrap-normal @max-2xs:pr-1')}>
        {name}
        <span className="hidden whitespace-nowrap tabular-nums @max-2xs:block">{phone}</span>
      </td>
      <td className="px-3 py-3 align-top font-semibold whitespace-nowrap tabular-nums @max-2xs:hidden">{phone}</td>
      <td className="px-3 py-3 align-top @max-2xs:px-1">
        {isEditing ? (
          <PrepEditField label={`${name}에 물어볼 것`} value={question} onChange={onQuestionChange} />
        ) : (
          question
        )}
      </td>
      <td className="px-1 py-1.5 text-center align-top">
        <PrepCheckBox label={`${name} 확인함`} isChecked={isChecked} onToggle={onToggle} />
      </td>
    </tr>
  );
}
