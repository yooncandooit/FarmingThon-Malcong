'use client';

import { ArrowRight, Phone } from 'lucide-react';

import Card from '@/components/common/display/card';
import Chip from '@/components/common/feedback/chip';
import { CARD_KIND_LABEL } from '@/constants/card';
import type { THelpCard } from '@/types/card/THelpCard';
import { cn } from '@/utils/cn';
import { guardDemoCall } from '@/utils/safety/demoCall';

import ConditionList from './conditionList';
import DistanceChip from './distanceChip';
import HelpCardReason from './helpCardReason';
import SourceTag from './sourceTag';

export default function HelpCard({ card }: { card: THelpCard }) {
  const { contact } = card;

  return (
    <Card className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-1.5">
        <Chip>{CARD_KIND_LABEL[card.kind]}</Chip>
        {card.distanceKm !== undefined && <DistanceChip km={card.distanceKm} />}
      </div>

      <div className="flex flex-col gap-1">
        <h3 className="text-title font-bold text-gray-900">{card.title}</h3>
        {card.summary && <p className="text-body text-gray-900">{card.summary}</p>}
      </div>

      <p className="flex items-start gap-1.5 rounded-md bg-pea-50 px-3 py-2.5 text-body-lg font-semibold text-gray-900">
        <ArrowRight size={18} aria-hidden className="mt-0.5 shrink-0 text-pea-700" />
        <span>
          <span className="sr-only">다음 행동: </span>
          {card.nextAction}
        </span>
      </p>

      {contact && (
        <a
          href={`tel:${contact.phone}`}
          onClick={(event) => guardDemoCall(event, contact.phone)}
          className={cn(
            'inline-flex items-center gap-1.5 self-start text-body font-semibold text-pea-700',
            'underline-offset-4 hover:underline',
          )}
        >
          <Phone size={15} aria-hidden />
          {contact.name} {contact.phone}
        </a>
      )}

      {card.conditions && card.conditions.length > 0 && <ConditionList conditions={card.conditions} />}

      {card.reason && <HelpCardReason reason={card.reason} />}

      <SourceTag source={card.source} verifyAt={card.verifyAt} />
    </Card>
  );
}
