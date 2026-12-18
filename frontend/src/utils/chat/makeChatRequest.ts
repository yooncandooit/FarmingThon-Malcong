import { SEOUL_CODE } from '@/constants/district';
import { ENV } from '@/constants/env';
import { useDemoStore } from '@/stores/demoStore';
import { getConvState, useSessionStore } from '@/stores/sessionStore';
import type { TChatMessage, TChatRequest } from '@/types/chat/TChat';

export const makeChatRequest = (text: string, previous: TChatMessage[]): TChatRequest => {
  const { region } = useSessionStore.getState();

  return {
    text,
    history: previous.filter((item) => item.text).map((item) => ({ role: item.role, text: item.text })),
    state: getConvState(),
    guCode: region?.guCode ?? SEOUL_CODE,
    dongCode: region?.dongCode,
    demo: ENV.DEMO_MODE ? { demoMode: true, forceLlmFail: useDemoStore.getState().isAiOff } : undefined,
  };
};
