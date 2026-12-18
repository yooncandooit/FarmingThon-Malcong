'use client';

import { ArrowUp, Mic, MicOff } from 'lucide-react';
import { useCallback, useState } from 'react';

import IconButton from '@/components/common/inputs/iconButton';
import { MAX_MESSAGE_LENGTH } from '@/constants/chat';
import useSpeechInput from '@/hooks/speech/useSpeechInput';
import { cn } from '@/utils/cn';

type TChatComposerProps = {
  onSend: (text: string) => void;
};

export default function ChatComposer({ onSend }: TChatComposerProps) {
  const [text, setText] = useState('');
  const appendText = useCallback((spoken: string) => setText((prev) => (prev ? `${prev} ${spoken}` : spoken)), []);
  const speech = useSpeechInput(appendText);

  const submit = () => {
    const trimmed = text.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setText('');
  };

  return (
    <div className="flex flex-col gap-1.5">
      <form
        className="flex items-end gap-1 rounded-xl border border-gray-300 bg-white p-1 focus-within:border-pea-500"
        onSubmit={(event) => {
          event.preventDefault();
          submit();
        }}
      >
        {speech.isSupported && (
          <IconButton
            label={speech.isListening ? '음성 입력 멈추기' : '말로 입력하기'}
            icon={speech.isListening ? <MicOff size={20} /> : <Mic size={20} />}
            tone={speech.isListening ? 'active' : 'default'}
            size="sm"
            className={speech.isListening ? undefined : 'border-0'}
            onClick={speech.toggle}
          />
        )}
        <label htmlFor="chat-input" className="sr-only">
          고민 입력
        </label>
        <textarea
          id="chat-input"
          rows={1}
          value={text}
          maxLength={MAX_MESSAGE_LENGTH}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
              event.preventDefault();
              submit();
            }
          }}
          placeholder="편하게 이야기해 주세요"
          className={cn(
            'field-sizing-content max-h-32 min-h-9 min-w-0 flex-1 resize-none bg-transparent px-2 py-1.5',
            'text-body-lg outline-none placeholder:text-pea-700',
          )}
        />
        <IconButton
          label="보내기"
          icon={<ArrowUp size={20} />}
          tone="pea"
          size="sm"
          type="submit"
          disabled={!text.trim()}
        />
      </form>
      <p className="px-2 text-caption text-gray-900">이름이나 전화번호는 적지 않아도 돼요. 대화는 저장되지 않아요.</p>
    </div>
  );
}
