'use client';

import { useId } from 'react';

import type { TCrisisKind } from '@/constants/emergency';
import useNearbyPolice from '@/hooks/region/useNearbyPolice';
import type { Place } from '@/types/api';
import { cn } from '@/utils/cn';

import EmergencyCallCard from './emergencyCallCard';
import { GUIDE, PRIMARY_CONTACTS } from './emergencyGuide';
import NearbyPolice from './nearbyPolice';

type TEmergencyPanelProps = {
  kind?: TCrisisKind;
  nearbyPolice?: Place;
  children?: React.ReactNode;
};

export default function EmergencyPanel({ kind = 'danger', nearbyPolice, children }: TEmergencyPanelProps) {
  const titleId = useId();
  const hasPolice = kind !== 'fire';
  const found = useNearbyPolice(hasPolice && kind !== 'selfharm' && !nearbyPolice);
  const police = nearbyPolice ?? found;
  const { title, description, Icon } = GUIDE[kind];
  const isDanger = kind !== 'selfharm';

  return (
    <section
      aria-labelledby={titleId}
      className={cn('flex flex-col gap-3 rounded-xl p-5', isDanger ? 'bg-emergency-50' : 'bg-pea-100')}
    >
      <div className="mb-1 flex items-start gap-3">
        <Icon size={28} aria-hidden className={cn('shrink-0', isDanger ? 'text-emergency-600' : 'text-pea-700')} />
        <div>
          <h2 id={titleId} className="text-title-lg font-bold text-gray-900">
            {title}
          </h2>
          <p className="mt-1 text-body-lg text-gray-900">{description}</p>
        </div>
      </div>
      <div className={cn(isDanger && 'grid grid-cols-2 gap-3')}>
        {PRIMARY_CONTACTS[kind].map((contact) => (
          <EmergencyCallCard key={contact} contact={contact} />
        ))}
      </div>
      {(kind === 'danger' || kind === 'selfharm') && <EmergencyCallCard contact="WOMEN_HOTLINE" />}
      {hasPolice && police && <NearbyPolice police={police} />}
      {children}
    </section>
  );
}
