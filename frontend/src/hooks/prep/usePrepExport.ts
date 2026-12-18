import { useRef, useState } from 'react';
import { toast } from 'sonner';

import type { TDocumentCard } from '@/types/card/TChatCard';
import type { TPrepSheet } from '@/types/prep/TPrep';
import { copyText } from '@/utils/copyText';
import { makePrepText } from '@/utils/prep/makePrepText';
import { saveAsImage } from '@/utils/prep/saveAsImage';
import { forgetCopiedSentence } from '@/utils/safety/copiedSentence';

export default function usePrepExport(sheet: TPrepSheet, documents: TDocumentCard[], onFinish: () => void) {
  const [isSaving, setIsSaving] = useState(false);
  const captureRef = useRef<HTMLDivElement>(null);

  const save = async () => {
    if (!captureRef.current) return;
    setIsSaving(true);
    try {
      await saveAsImage(captureRef.current);
      toast('이미지로 저장했어요. 파일 이름은 메모예요.');
      onFinish();
    } catch {
      toast('이미지로 저장하지 못했어요. 화면을 캡처해 주세요.');
    } finally {
      setIsSaving(false);
    }
  };

  const copy = async () => {
    onFinish();
    try {
      await copyText(makePrepText(sheet, documents), null);
      forgetCopiedSentence();
      toast('준비서를 글로 복사했어요. 필요한 곳에 붙여 넣어 주세요.');
    } catch {
      toast('복사하지 못했어요. 화면을 보면서 말해 주세요.');
    }
  };

  return { captureRef, isSaving, save, copy };
}
