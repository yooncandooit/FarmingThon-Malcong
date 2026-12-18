import { cn } from '@/utils/cn';

export default function MapFallback({ message, className }: { message: string; className?: string }) {
  return (
    <div
      className={cn(
        'flex h-80 w-full items-center justify-center rounded-lg border border-dashed border-gray-300',
        'bg-gray-50 p-6 text-center text-body text-gray-900',
        className,
      )}
    >
      {message}
    </div>
  );
}
