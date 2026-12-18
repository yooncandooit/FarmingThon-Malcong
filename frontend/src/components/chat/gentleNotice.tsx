import { Leaf } from 'lucide-react';

export default function GentleNotice({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex gap-2.5 rounded-lg bg-pea-50 px-4 py-3 text-body text-gray-900">
      <Leaf size={18} aria-hidden className="mt-0.5 shrink-0 text-pea-600" />
      <p>{children}</p>
    </div>
  );
}
