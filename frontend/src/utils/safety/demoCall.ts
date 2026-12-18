import type { MouseEvent } from 'react';
import { toast } from 'sonner';

import { ENV } from '@/constants/env';

export const guardDemoCall = (event: MouseEvent<HTMLAnchorElement>, number: string) => {
  if (!ENV.DEMO_MODE) return;
  event.preventDefault();
  toast(`시연용 화면이라 ${number}에 실제로 연결되지 않아요.`);
};
