import type { Ref } from 'react';

import Button from '@/components/common/inputs/button';
import { cn } from '@/utils/cn';

type TFirstSentenceFieldProps = {
  ref: Ref<HTMLTextAreaElement>;
  value: string;
  description: string;
  isSkipped: boolean;
  onChange: (value: string) => void;
  onSkipChange: (isSkipped: boolean) => void;
};

export default function FirstSentenceField({
  ref,
  value,
  description,
  isSkipped,
  onChange,
  onSkipChange,
}: TFirstSentenceFieldProps) {
  if (isSkipped) {
    return (
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-body">문장 없이 채팅만 열어요.</p>
        <Button size="sm" variant="outline" onClick={() => onSkipChange(false)}>
          문장 다시 쓰기
        </Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2">
      <label htmlFor="first-sentence" className="text-title font-bold">
        처음 보낼 문장
      </label>
      <p className="text-body">{description}</p>
      <textarea
        ref={ref}
        id="first-sentence"
        value={value}
        rows={3}
        placeholder="상담하고 싶은 일을 적어 주세요"
        onChange={(event) => onChange(event.target.value)}
        className={cn(
          'field-sizing-content w-full resize-none rounded-md border border-pea-500 bg-pea-50 px-3',
          'py-2.5 text-body-lg outline-none focus:bg-white',
        )}
      />
      <Button size="sm" variant="outline" className="self-end" onClick={() => onSkipChange(true)}>
        건너뛰기
      </Button>
    </div>
  );
}
