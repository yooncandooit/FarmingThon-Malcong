'use client';

import { useEffect } from 'react';

import { usePreferenceStore } from '@/stores/preferenceStore';

export default function useTextSize() {
  const textSize = usePreferenceStore((state) => state.textSize);
  const setTextSize = usePreferenceStore((state) => state.setTextSize);

  useEffect(() => {
    document.documentElement.dataset.textSize = textSize;
  }, [textSize]);

  return { textSize, setTextSize };
}
