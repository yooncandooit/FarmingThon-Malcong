import PrepPreview from '@/components/prep/prepPreview';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TPrepSheet } from '@/types/prep/TPrep';

import ChatCardPreview from './chatCardPreview';

type TCardCollectionProps = {
  cards: TChatCard[];
  prep: TPrepSheet | null;
  onOpenCard: (card: TChatCard) => void;
  onOpenPrep: () => void;
};

export default function CardCollection({ cards, prep, onOpenCard, onOpenPrep }: TCardCollectionProps) {
  if (cards.length === 0 && !prep) {
    return (
      <div className="py-16 text-center">
        <p className="text-body-lg text-gray-900">
          아직 받은 카드가 없어요.
          <br />
          말콩과 이야기하면 여기에 모여요.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <p className="rounded-md bg-notice-50 px-3.5 py-2.5 text-body text-gray-900">
        채팅에서 받은 도움 카드들이에요.
        <br />
        채팅을 나가면 모두 사라져요. 준비서는 이미지로 저장해둘 수 있어요.
      </p>
      {prep && <PrepPreview sheet={prep} onOpen={onOpenPrep} />}
      <ul className="flex flex-col gap-2">
        {cards.map((card) => (
          <li key={card.id}>
            <ChatCardPreview card={card} onOpen={onOpenCard} />
          </li>
        ))}
      </ul>
    </div>
  );
}
