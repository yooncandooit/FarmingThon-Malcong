'use client';

import { useEffect } from 'react';

import { AI_OFF_KEY } from '@/constants/demo';
import { ENV } from '@/constants/env';
import { useDemoStore } from '@/stores/demoStore';

export default function useAiOffShortcut() {
  useEffect(() => {
    if (!ENV.DEMO_MODE) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.code !== AI_OFF_KEY || !event.shiftKey || !event.altKey || event.repeat) return;
      event.preventDefault();
      useDemoStore.getState().toggleAi();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);
}
