'use client';

import { MessageSquareText, Phone } from 'lucide-react';

import { EMERGENCY_CONTACTS, type TEmergencyContactKey } from '@/constants/emergency';
import { cn } from '@/utils/cn';
import { guardDemoCall } from '@/utils/safety/demoCall';

type TEmergencyCallButtonProps = {
  contact: TEmergencyContactKey;
  isNarrow?: boolean;
};

export default function EmergencyCallButton({ contact, isNarrow = false }: TEmergencyCallButtonProps) {
  const { number, href, label } = EMERGENCY_CONTACTS[contact];
  const isDispatch = number === '112' || number === '119';
  const Icon = href.startsWith('sms:') ? MessageSquareText : Phone;

  return (
    <a
      href={href}
      onClick={(event) => guardDemoCall(event, number)}
      className={cn(
        'inline-flex h-12 items-center justify-center gap-1.5 rounded-full px-4 text-body-lg',
        'font-bold whitespace-nowrap',
        isNarrow && 'max-xs:px-1 max-xs:text-body',
        isDispatch
          ? 'bg-emergency-600 text-white hover:bg-emergency-700'
          : 'bg-white text-gray-900 ring-1 ring-gray-300',
      )}
    >
      <Icon size={15} aria-hidden className={cn(isNarrow && 'max-xs:hidden')} />
      {label}
    </a>
  );
}
