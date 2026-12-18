import { cn } from '@/utils/cn';

type TPrepEditFieldProps = { label: string; value: string; onChange: (value: string) => void };

export default function PrepEditField({ label, value, onChange }: TPrepEditFieldProps) {
  return (
    <textarea
      aria-label={label}
      value={value}
      rows={1}
      onChange={(event) => onChange(event.target.value)}
      className={cn(
        'field-sizing-content w-full resize-none rounded-sm border border-pea-500 bg-pea-50 px-2',
        'py-1.5 outline-none focus:bg-white',
      )}
    />
  );
}
