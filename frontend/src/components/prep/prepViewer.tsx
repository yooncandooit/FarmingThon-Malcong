'use client';

import { useState } from 'react';

import Button from '@/components/common/inputs/button';
import AiNotice from '@/components/safety/aiNotice';
import useSessionDocuments from '@/hooks/card/useSessionDocuments';
import usePrepExport from '@/hooks/prep/usePrepExport';
import type { TDocumentCard } from '@/types/card/TChatCard';
import type { TPrepSheet } from '@/types/prep/TPrep';

import Clipboard from './clipboard';
import PrepActions from './prepActions';
import PrepChart from './prepChart';
import PrepSaveConfirm from './prepSaveConfirm';

type TMode = 'view' | 'edit' | 'confirm';

type TPrepViewerProps = {
  sheet: TPrepSheet;
  onChange: (sheet: TPrepSheet) => void;
  onOpenDocument: (card: TDocumentCard) => void;
};

const removeBlank = (lines: string[]) => lines.map((line) => line.trim()).filter(Boolean);

export default function PrepViewer({ sheet, onChange, onOpenDocument }: TPrepViewerProps) {
  const documents = useSessionDocuments();
  const [mode, setMode] = useState<TMode>('view');
  const showSheet = () => setMode('view');
  const { captureRef, isSaving, save, copy } = usePrepExport(sheet, documents, showSheet);

  const finishEditing = () => {
    onChange({ ...sheet, situation: removeBlank(sheet.situation), todos: removeBlank(sheet.todos) });
    showSheet();
  };

  return (
    <div className="flex flex-col gap-3">
      <div className="-mx-2">
        <div ref={captureRef} className="px-2 pt-1 pb-4">
          <Clipboard>
            <PrepChart sheet={sheet} documents={documents} isEditing={mode === 'edit'} onChange={onChange} />
          </Clipboard>
        </div>
      </div>

      {mode === 'view' && (
        <PrepActions
          documents={documents}
          onSave={() => setMode('confirm')}
          onEdit={() => setMode('edit')}
          onCopy={copy}
          onOpenDocument={onOpenDocument}
        />
      )}
      {mode === 'edit' && (
        <Button fullWidth onClick={finishEditing}>
          다 고쳤어요
        </Button>
      )}
      {mode === 'confirm' && <PrepSaveConfirm isSaving={isSaving} onSave={save} onCopy={copy} onCancel={showSheet} />}

      <p className="text-caption text-gray-900">기관에 자동으로 보내지 않아요. 직접 보여 주거나 읽어 주세요.</p>
      {documents.length > 0 && (
        <p className="text-caption text-gray-900">가져갈 서류에 한 체크만 이 기기에 남아요. 대화는 남지 않아요.</p>
      )}
      <AiNotice />
    </div>
  );
}
