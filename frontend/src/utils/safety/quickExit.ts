import { QUICK_EXIT_URL } from '@/constants/links';
import { clearChecklist } from '@/stores/checklistStore';
import { useSessionStore } from '@/stores/sessionStore';

import { clearCopiedSentenceThen } from './copiedSentence';

export const quickExit = () => {
  useSessionStore.getState().reset();
  clearChecklist();
  document.title = '날씨';
  clearCopiedSentenceThen(() => window.location.replace(QUICK_EXIT_URL));
};
