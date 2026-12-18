'use client';

import { useRef } from 'react';
import { toast } from 'sonner';

import Card from '@/components/common/display/card';
import useFirstSentence from '@/hooks/card/useFirstSentence';
import type { TSafetyCard } from '@/types/card/TChatCard';
import { copyText } from '@/utils/copyText';
import { watchCopiedSentence } from '@/utils/safety/copiedSentence';

import FirstSentenceField from './firstSentenceField';
import OpenChatGuide from './openChatGuide';

export default function SafetyChatSection({ card, url }: { card: TSafetyCard; url: string }) {
  const { sentence, isPreparing, isFallback, isSkipped, editSentence, skipSentence } = useFirstSentence(card);
  const fieldRef = useRef<HTMLTextAreaElement>(null);
  const textToCopy = isSkipped ? '' : sentence.trim();

  const getDescription = () => {
    if (isPreparing) return '문장을 준비하고 있어요. 직접 적어도 돼요.';
    return isFallback
      ? '바로 쓸 수 있는 문장을 적어 두었어요. 눌러서 바꿔도 돼요.'
      : '말해 준 내용으로 적었어요. 눌러서 바꿔도 돼요.';
  };

  const copySentence = () => {
    if (!textToCopy) return;
    copyText(textToCopy, fieldRef.current).then(
      () => {
        watchCopiedSentence();
        toast('문장을 복사했어요. 채팅 창에 붙여 넣어 주세요.');
      },
      () => toast('문장을 복사하지 못했어요. 문장을 길게 눌러 직접 복사해 주세요.'),
    );
  };

  return (
    <Card className="flex flex-col gap-4">
      <FirstSentenceField
        ref={fieldRef}
        value={sentence}
        description={getDescription()}
        isSkipped={isSkipped}
        onChange={editSentence}
        onSkipChange={skipSentence}
      />
      <OpenChatGuide url={url} willCopy={textToCopy !== ''} onOpen={copySentence} />
    </Card>
  );
}
