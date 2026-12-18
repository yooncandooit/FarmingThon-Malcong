'use client';

import { useState } from 'react';

import type { TChatSheet } from '@/types/chat/TChatSheet';

export default function useChatSheets() {
  const [sheets, setSheets] = useState<TChatSheet[]>([]);

  return {
    sheet: sheets.at(-1),
    depth: sheets.length,
    open: (next: TChatSheet) => setSheets((prev) => [...prev, next]),
    back: () => setSheets((prev) => prev.slice(0, -1)),
    close: () => setSheets([]),
  };
}
