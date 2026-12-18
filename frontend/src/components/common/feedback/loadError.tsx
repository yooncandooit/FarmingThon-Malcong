import Button from '@/components/common/inputs/button';

export default function LoadError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert" className="flex flex-wrap items-center justify-between gap-2">
      <p>{message}</p>
      <Button size="sm" variant="outline" onClick={onRetry}>
        다시 시도
      </Button>
    </div>
  );
}
