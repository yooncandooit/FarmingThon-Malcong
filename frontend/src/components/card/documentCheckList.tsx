import type { TDocumentCard } from '@/types/card/TChatCard';

import DocumentCheckItem from './documentCheckItem';

type TDocumentCheckListProps = {
  docs: TDocumentCard['bringDocs'];
  isChecked: (name: string) => boolean;
  onToggle: (name: string) => void;
};

export default function DocumentCheckList({ docs, isChecked, onToggle }: TDocumentCheckListProps) {
  return (
    <ul className="divide-y divide-gray-300">
      {docs.map((doc) => (
        <DocumentCheckItem
          key={doc.name}
          doc={doc}
          isChecked={isChecked(doc.name)}
          onToggle={() => onToggle(doc.name)}
        />
      ))}
    </ul>
  );
}
