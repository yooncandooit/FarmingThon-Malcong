import type { TCrisisKind } from '@/constants/emergency';
import { useSessionStore } from '@/stores/sessionStore';
import { makeCrisisReply } from '@/utils/safety/makeCrisisReply';

export const showEmergency = (kind: TCrisisKind) => {
  const { messages, enterCrisis, addMessage } = useSessionStore.getState();
  enterCrisis(kind);
  return addMessage(makeCrisisReply(kind, messages));
};
