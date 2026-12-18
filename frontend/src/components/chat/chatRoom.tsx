'use client';

import CardCollection from '@/components/card/cardCollection';
import CardCollectionButton from '@/components/card/cardCollectionButton';
import ChatCardDetail from '@/components/card/chatCardDetail';
import AiOffBadge from '@/components/demo/aiOffBadge';
import EmergencyBar from '@/components/emergency/emergencyBar';
import PrepViewer from '@/components/prep/prepViewer';
import useChat from '@/hooks/chat/useChat';
import useChatSheets from '@/hooks/chat/useChatSheets';
import { useSessionStore } from '@/stores/sessionStore';
import type { TChatCard } from '@/types/card/TChatCard';

import ChatComposer from './chatComposer';
import ChatLog from './chatLog';
import ChatSheet from './chatSheet';

const SHEET_TITLE = { collection: '카드 모아보기', card: '자세히 보기', prep: '준비서 보기' } as const;

export default function ChatRoom() {
  const { messages, cards, prep, crisisKind, updatePrep } = useSessionStore();
  const { isReplying, send, retry } = useChat();
  const { sheet, depth, open, back, close } = useChatSheets();

  const openCard = (card: TChatCard) => open({ kind: 'card', card });
  const openPrep = () => open({ kind: 'prep' });

  return (
    <div className="relative flex min-h-0 flex-1 flex-col">
      <div inert={sheet !== undefined} className="flex min-h-0 flex-1 flex-col">
        <div className="absolute top-14 right-4 z-10 max-sm:right-3 max-2xs:right-2">
          <CardCollectionButton count={cards.length + (prep ? 1 : 0)} onClick={() => open({ kind: 'collection' })} />
        </div>

        <ChatLog
          messages={messages}
          prep={prep}
          crisisKind={crisisKind}
          isReplying={isReplying}
          onSend={send}
          onRetry={retry}
          onOpenCard={openCard}
          onOpenPrep={openPrep}
        />

        <div className="flex flex-col gap-2 border-t border-gray-100 bg-gray-25 px-4 pt-2.5 pb-3">
          <AiOffBadge />
          {crisisKind && <EmergencyBar kind={crisisKind} />}
          <ChatComposer onSend={send} />
        </div>
      </div>

      {sheet && (
        <ChatSheet key={depth} title={SHEET_TITLE[sheet.kind]} onClose={close} onBack={depth > 1 ? back : undefined}>
          {sheet.kind === 'collection' && (
            <CardCollection cards={cards} prep={prep} onOpenCard={openCard} onOpenPrep={openPrep} />
          )}
          {sheet.kind === 'card' && (
            <ChatCardDetail card={cards.find((card) => card.id === sheet.card.id) ?? sheet.card} />
          )}
          {sheet.kind === 'prep' && prep && <PrepViewer sheet={prep} onChange={updatePrep} onOpenDocument={openCard} />}
        </ChatSheet>
      )}
    </div>
  );
}
