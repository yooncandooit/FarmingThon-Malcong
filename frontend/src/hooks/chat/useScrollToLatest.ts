'use client';

import { useEffect, useRef } from 'react';

export default function useScrollToLatest(messageCount: number, isReplying: boolean) {
  const scrollerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const scroller = scrollerRef.current;
    if (!scroller || messageCount === 0) return;
    const lastMine = [...scroller.querySelectorAll<HTMLElement>('[data-role="user"]')].at(-1);
    const bottom = scroller.scrollHeight - scroller.clientHeight;
    const headerHeight = parseFloat(getComputedStyle(scroller).paddingTop);
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    scroller.scrollTo({
      top: lastMine ? Math.min(bottom, lastMine.offsetTop - headerHeight) : bottom,
      behavior: reduceMotion ? 'auto' : 'smooth',
    });
  }, [messageCount, isReplying]);

  return scrollerRef;
}
