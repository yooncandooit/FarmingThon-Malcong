'use client';

import useAiOffShortcut from '@/hooks/demo/useAiOffShortcut';
import { useDemoStore } from '@/stores/demoStore';

export default function AiOffBadge() {
  useAiOffShortcut();
  const isAiOff = useDemoStore((state) => state.isAiOff);

  if (!isAiOff) return null;
  return (
    <p
      role="status"
      className="self-end rounded-full border border-gray-900 bg-white px-3 py-1 text-caption font-bold text-gray-900"
    >
      AI 꺼짐
    </p>
  );
}
