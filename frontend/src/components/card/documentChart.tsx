import Clipboard from '@/components/prep/clipboard';
import { cn } from '@/utils/cn';

type TDocumentChartProps = { title: string; progress: string; children: React.ReactNode };

export default function DocumentChart({ title, progress, children }: TDocumentChartProps) {
  return (
    <Clipboard>
      <article className="overflow-hidden rounded-xs bg-white text-body text-gray-900">
        <header
          className={cn(
            'flex flex-wrap items-end justify-between gap-x-3 gap-y-0.5 border-b-2 border-gray-900 px-3',
            'pt-3 pb-2.5 sm:px-4',
          )}
        >
          <h3 className="text-title-lg font-bold">{title}</h3>
          <p className="text-caption font-semibold">{progress}</p>
        </header>
        {children}
      </article>
    </Clipboard>
  );
}
