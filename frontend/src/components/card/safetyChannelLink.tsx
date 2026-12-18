import { Globe, MessageSquareText, Phone } from 'lucide-react';

import type { TSafetyCard } from '@/types/card/TChatCard';
import { cn } from '@/utils/cn';
import { guardDemoCall } from '@/utils/safety/demoCall';

type TChannel = TSafetyCard['channels'][number];

const ICON = { sms: MessageSquareText, call: Phone, web: Globe, chat: Globe } as const;

const getHref = ({ kind, phone, url }: TChannel) => {
  if (phone) return kind === 'sms' ? `sms:${phone}` : `tel:${phone}`;
  return url;
};

export default function SafetyChannelLink({ channel }: { channel: TChannel }) {
  const href = getHref(channel);
  const Icon = ICON[channel.kind];
  if (!href) return null;

  return (
    <a
      href={href}
      {...(channel.phone
        ? { onClick: (event) => guardDemoCall(event, channel.phone ?? '') }
        : { target: '_blank', rel: 'noopener noreferrer' })}
      className={cn(
        'flex min-h-12 items-center gap-2.5 rounded-md border border-gray-300 bg-white px-3.5 py-2',
        'text-body-lg font-semibold text-gray-900 hover:bg-gray-50',
      )}
    >
      <Icon size={18} aria-hidden className="shrink-0 text-pea-700" />
      <span className="flex-1">{channel.name}</span>
      {channel.kind === 'call' && channel.hours && <span className="text-body font-medium">{channel.hours}</span>}
    </a>
  );
}
