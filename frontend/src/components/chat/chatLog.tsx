'use client';

import { SAFE_NOW } from '@/constants/chat';
import type { TCrisisKind } from '@/constants/emergency';
import useScrollToLatest from '@/hooks/chat/useScrollToLatest';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TChatMessage } from '@/types/chat/TChat';
import type { TPrepSheet } from '@/types/prep/TPrep';

import ChatMessage from './chatMessage';
import ChatWelcome from './chatWelcome';
import QuickReplies from './quickReplies';
import TypingIndicator from './typingIndicator';

type TChatLogProps = {
  messages: TChatMessage[];
  prep: TPrepSheet | null;
  crisisKind: TCrisisKind | null;
  isReplying: boolean;
  onSend: (text: string) => void;
  onRetry: () => void;
  onOpenCard: (card: TChatCard) => void;
  onOpenPrep: () => void;
};

export default function ChatLog({
  messages,
  prep,
  crisisKind,
  isReplying,
  onSend,
  onRetry,
  onOpenCard,
  onOpenPrep,
}: TChatLogProps) {
  const scrollerRef = useScrollToLatest(messages.length, isReplying);
  const last = messages.at(-1);
  const isAnswered = last?.role === 'assistant' && !last.canRetry && !last.joinedAgent;
  const emergencyId =
    crisisKind && crisisKind !== 'selfharm' ? messages.findLast((message) => message.emergency)?.id : undefined;

  return (
    <div ref={scrollerRef} className="relative min-h-0 flex-1 overflow-y-auto mask-under-header px-4 pt-28 pb-4">
      {!last && <ChatWelcome onSelect={onSend} />}
      <div role="log" aria-label="말콩과 나눈 이야기" className="flex flex-col gap-3">
        {messages.map((message) => (
          <div key={message.id} data-role={message.role} className="animate-fade-in-up">
            <ChatMessage
              message={message}
              prep={prep}
              isWaiting={isReplying && message === last && Boolean(message.cards) && !message.text}
              onOpenCard={onOpenCard}
              onOpenPrep={onOpenPrep}
              onSafe={message.id === emergencyId ? () => onSend(SAFE_NOW) : undefined}
            />
          </div>
        ))}
        {isReplying && last && !isAnswered && <TypingIndicator />}
      </div>
      {last?.canRetry && !isReplying && <QuickReplies options={['다시 시도']} onSelect={onRetry} className="pt-3" />}
      {last?.quickReplies && !isReplying && (
        <QuickReplies options={last.quickReplies} onSelect={onSend} className="pt-3" />
      )}
    </div>
  );
}
