'use client';

import useQuickExitShortcut from '@/hooks/safety/useQuickExitShortcut';
import { cn } from '@/utils/cn';

import BackToBenefitButton from './backToBenefitButton';
import DangerButton from './dangerButton';
import QuickExitButton from './quickExitButton';
import TextSizeToggle from './textSizeToggle';

type TSafetyBarProps = {
  onAskLeave?: () => void;
  onDanger: () => void;
};

export default function SafetyBar({ onAskLeave, onDanger }: TSafetyBarProps) {
  useQuickExitShortcut();

  return (
    <header
      className={cn(
        'pointer-events-none absolute inset-x-0 top-0 z-40 flex h-14 items-center justify-between',
        'gap-2 px-4 *:pointer-events-auto max-sm:px-3 max-2xs:px-2',
      )}
    >
      <div className="flex items-center gap-1.5 max-sm:gap-1">
        <BackToBenefitButton onAskLeave={onAskLeave} />
        <DangerButton onClick={onDanger} />
        <TextSizeToggle
          className={cn(
            'max-sm:absolute max-sm:top-15 max-sm:left-3 max-2xs:left-2 sheet-open:max-sm:static',
            'modal-open:max-sm:invisible',
          )}
        />
      </div>
      <QuickExitButton />
    </header>
  );
}
