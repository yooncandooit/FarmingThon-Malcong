import type { TCrisisKind, TEmergencyContactKey } from '@/constants/emergency';
import { cn } from '@/utils/cn';

import EmergencyCallButton from './emergencyCallButton';

const BAR_CONTACTS: Record<TCrisisKind, TEmergencyContactKey[]> = {
  danger: ['POLICE', 'POLICE_TEXT', 'WOMEN_HOTLINE'],
  arson: ['POLICE', 'POLICE_TEXT'],
  fire: ['FIRE', 'FIRE_TEXT'],
  selfharm: ['LIFE_HOTLINE', 'WOMEN_HOTLINE'],
};

export default function EmergencyBar({ kind }: { kind: TCrisisKind }) {
  const contacts = BAR_CONTACTS[kind];
  const isThree = contacts.length === 3;

  return (
    <div role="group" aria-label="긴급 연락" className={cn('grid gap-2', isThree ? 'grid-cols-3' : 'grid-cols-2')}>
      {contacts.map((contact) => (
        <EmergencyCallButton key={contact} contact={contact} isNarrow={isThree} />
      ))}
    </div>
  );
}
