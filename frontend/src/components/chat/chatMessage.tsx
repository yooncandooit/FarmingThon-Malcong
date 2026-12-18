import ChatCardPreview from '@/components/card/chatCardPreview';
import EmergencyPanel from '@/components/emergency/emergencyPanel';
import SafeNowButton from '@/components/emergency/safeNowButton';
import PrepPreview from '@/components/prep/prepPreview';
import useLatestCards from '@/hooks/card/useLatestCards';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TChatMessage } from '@/types/chat/TChat';
import type { TPrepSheet } from '@/types/prep/TPrep';

import AgentChip from './agentChip';
import GentleNotice from './gentleNotice';
import MessageBubble from './messageBubble';
import TypingIndicator from './typingIndicator';

const NO_CARDS: TChatCard[] = [];

type TChatMessageProps = {
  message: TChatMessage;
  prep: TPrepSheet | null;
  isWaiting: boolean;
  onOpenCard: (card: TChatCard) => void;
  onOpenPrep: () => void;
  onSafe?: () => void;
};

export default function ChatMessage({ message, prep, isWaiting, onOpenCard, onOpenPrep, onSafe }: TChatMessageProps) {
  const cards = useLatestCards(message.cards ?? NO_CARDS);

  if (message.emergency && message.emergency !== 'selfharm') {
    return (
      <EmergencyPanel kind={message.emergency} nearbyPolice={message.nearbyPolice}>
        {onSafe && <SafeNowButton onClick={onSafe} />}
      </EmergencyPanel>
    );
  }
  if (message.joinedAgent) {
    return (
      <div className="flex justify-center">
        <AgentChip agent={message.joinedAgent} isNew />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2">
      {isWaiting && <TypingIndicator />}
      {message.text && <MessageBubble role={message.role}>{message.text}</MessageBubble>}
      {message.role === 'assistant' && (message.notice || message.emergency || message.cards || message.hasPrep) && (
        <div className="flex max-w-lg flex-col gap-2">
          {message.notice && <GentleNotice>{message.notice}</GentleNotice>}
          {message.emergency && <EmergencyPanel kind={message.emergency} nearbyPolice={message.nearbyPolice} />}
          {cards.map((card) => (
            <ChatCardPreview key={card.id} card={card} onOpen={onOpenCard} />
          ))}
          {message.hasPrep && prep && <PrepPreview sheet={prep} onOpen={onOpenPrep} />}
        </div>
      )}
    </div>
  );
}
