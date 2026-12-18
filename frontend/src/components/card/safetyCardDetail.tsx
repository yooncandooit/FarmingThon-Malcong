'use client';

import Card from '@/components/common/display/card';
import AiNotice from '@/components/safety/aiNotice';
import type { TSafetyCard } from '@/types/card/TChatCard';

import SafetyChannelLink from './safetyChannelLink';
import SafetyChatSection from './safetyChatSection';
import SourceTag from './sourceTag';

export default function SafetyCardDetail({ card }: { card: TSafetyCard }) {
  const chat = card.channels.find((channel) => channel.kind === 'chat');
  const others = card.channels.filter((channel) => channel !== chat);

  return (
    <div className="flex flex-col gap-3 text-gray-900">
      <h3 className="text-title-lg font-bold">{card.title}</h3>

      {chat?.url && <SafetyChatSection card={card} url={chat.url} />}

      {others.length > 0 && (
        <Card className="flex flex-col gap-2">
          <h4 className="text-title font-bold">다른 방법</h4>
          {others.map((channel) => (
            <SafetyChannelLink key={channel.name} channel={channel} />
          ))}
        </Card>
      )}

      <SourceTag source={card.source} />
      <AiNotice />
    </div>
  );
}
