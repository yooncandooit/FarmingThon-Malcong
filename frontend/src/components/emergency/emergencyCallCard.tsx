'use client';

import { MessageSquareText, Phone } from 'lucide-react';

import { EMERGENCY_CONTACTS, type TEmergencyContactKey } from '@/constants/emergency';
import { cn } from '@/utils/cn';
import { guardDemoCall } from '@/utils/safety/demoCall';

export default function EmergencyCallCard({ contact }: { contact: TEmergencyContactKey }) {
  const { number, href, label, description } = EMERGENCY_CONTACTS[contact];
  const isDispatch = number === '112' || number === '119';
  const Icon = href.startsWith('sms:') ? MessageSquareText : Phone;

  return (
    <a
      href={href}
      onClick={(event) => guardDemoCall(event, number)}
      className={cn(
        'flex gap-3 rounded-lg p-4',
        isDispatch
          ? 'flex-col items-center bg-emergency-600 px-2 text-center text-white hover:bg-emergency-700'
          : 'items-center bg-white text-left text-gray-900 ring-2 ring-gray-900',
      )}
    >
      <span
        className={cn(
          'flex size-11 shrink-0 items-center justify-center rounded-full',
          isDispatch ? 'bg-white/20' : 'bg-gray-100',
        )}
      >
        <Icon size={22} aria-hidden />
      </span>
      <span className="flex flex-col">
        <span className="text-title font-bold whitespace-nowrap">{label}</span>
        <span className="text-body">{description}</span>
      </span>
    </a>
  );
}
