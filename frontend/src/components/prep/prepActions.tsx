import { ChevronRight, Copy, Download, Pencil } from 'lucide-react';

import Button from '@/components/common/inputs/button';
import type { TDocumentCard } from '@/types/card/TChatCard';

type TPrepActionsProps = {
  documents: TDocumentCard[];
  onSave: () => void;
  onEdit: () => void;
  onCopy: () => void;
  onOpenDocument: (card: TDocumentCard) => void;
};

export default function PrepActions({ documents, onSave, onEdit, onCopy, onOpenDocument }: TPrepActionsProps) {
  return (
    <>
      <div className="grid grid-cols-2 gap-2">
        <Button fullWidth className="px-2" onClick={onSave}>
          <Download size={18} aria-hidden />내 기기에 저장
        </Button>
        <Button variant="outline" fullWidth className="px-2" onClick={onEdit}>
          <Pencil size={16} aria-hidden />
          내용 고치기
        </Button>
        <Button variant="outline" fullWidth className="col-span-2 px-2" onClick={onCopy}>
          <Copy size={16} aria-hidden />
          글로 복사하기
        </Button>
      </div>
      {documents.map((card) => (
        <Button key={card.id} variant="outline" fullWidth onClick={() => onOpenDocument(card)}>
          {card.serviceName} 서류 발급 방법 보기
          <ChevronRight size={18} aria-hidden />
        </Button>
      ))}
    </>
  );
}
