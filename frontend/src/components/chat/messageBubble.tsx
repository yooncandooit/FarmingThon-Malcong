import type { TChatRole } from '@/types/chat/TChat';
import { cn } from '@/utils/cn';

export default function MessageBubble({ role, children }: { role: TChatRole; children: React.ReactNode }) {
  const isUser = role === 'user';

  return (
    <div className={cn('flex', isUser && 'justify-end')}>
      <p
        className={cn(
          'max-w-4/5 rounded-xl px-3.5 py-2.5 text-body-lg text-gray-900',
          isUser ? 'rounded-br-sm bg-pea-400' : 'rounded-bl-sm border border-gray-200 bg-white',
        )}
      >
        {children}
      </p>
    </div>
  );
}
