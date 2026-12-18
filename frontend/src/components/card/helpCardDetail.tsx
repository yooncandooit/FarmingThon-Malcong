import KakaoMap from '@/components/map/kakaoMap';
import AiNotice from '@/components/safety/aiNotice';
import type { THelpCard } from '@/types/card/THelpCard';

import HelpCard from './helpCard';

export default function HelpCardDetail({ card }: { card: THelpCard }) {
  return (
    <div className="flex flex-col gap-3">
      <HelpCard card={card} />
      {card.location && (
        <KakaoMap
          center={card.location}
          places={[{ id: card.id, name: card.title, ...card.location }]}
          level={4}
          className="h-64"
        />
      )}
      <AiNotice />
    </div>
  );
}
