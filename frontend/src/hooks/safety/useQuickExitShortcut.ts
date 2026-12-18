'use client';

import { useEffect } from 'react';

import { QUICK_EXIT_KEY } from '@/constants/links';
import { quickExit } from '@/utils/safety/quickExit';

export default function useQuickExitShortcut() {
  useEffect(() => {
    let pressedAt: number[] = [];
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key !== QUICK_EXIT_KEY.key) return;
      const now = Date.now();
      pressedAt = [...pressedAt.filter((time) => now - time < QUICK_EXIT_KEY.withinMs), now];
      if (pressedAt.length >= QUICK_EXIT_KEY.count) quickExit();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);
}
