import { cn } from '@/utils/cn';

import Clip from './clip';

export default function Clipboard({ children }: { children: React.ReactNode }) {
  return (
    <div
      className={cn(
        'relative mt-5 rounded-md bg-linear-160/srgb from-wood-300 via-wood-400 via-45% to-wood-600',
        'px-3 pt-9 pb-4 shadow-clipboard sm:px-5 sm:pb-6',
      )}
    >
      <Clip className="absolute -top-5 left-1/2 z-10 w-44 -translate-x-1/2 sm:w-52" />
      <div className="rounded-xs bg-white pt-9 shadow-paper">{children}</div>
    </div>
  );
}
