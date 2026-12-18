import useDocumentChecklist from '@/hooks/card/useDocumentChecklist';
import type { TDocumentCard } from '@/types/card/TChatCard';
import { cn } from '@/utils/cn';

import PrepCheckBox from './prepCheckBox';
import { CELL, CHECK_CELL, SECTION_TITLE, TABLE } from './prepStyles';

type TPrepDocumentsProps = { card: TDocumentCard; isReadOnly: boolean };

export default function PrepDocuments({ card, isReadOnly }: TPrepDocumentsProps) {
  const { required, isChecked, toggle } = useDocumentChecklist(card);

  return (
    <table className={TABLE}>
      <caption className={cn(SECTION_TITLE, 'border-b border-gray-200')}>
        {card.serviceName} 신청할 때 가져갈 서류
      </caption>
      <tbody className="divide-y divide-gray-200">
        {required.map(({ name }) => (
          <tr key={name}>
            <td className={CELL}>{name}</td>
            <td className={CHECK_CELL}>
              <PrepCheckBox
                label={`${name} 챙김`}
                isChecked={isChecked(name)}
                onToggle={isReadOnly ? undefined : () => toggle(name)}
              />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
