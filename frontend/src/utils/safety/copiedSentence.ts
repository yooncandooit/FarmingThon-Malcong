import { toast } from 'sonner';

const EXIT_WAIT_MS = 200;

let watcher: AbortController | null = null;

export const forgetCopiedSentence = () => {
  watcher?.abort();
  watcher = null;
};

const clearCopiedSentence = async () => {
  const current = watcher;
  if (!current) return false;
  try {
    await navigator.clipboard.writeText(' ');
  } catch {
    return false;
  }
  if (watcher !== current) return false;
  forgetCopiedSentence();
  return true;
};

export const watchCopiedSentence = () => {
  forgetCopiedSentence();
  watcher = new AbortController();
  const { signal } = watcher;

  const clear = async () => {
    if (await clearCopiedSentence()) toast('복사한 문장을 지웠어요. 필요하면 다시 복사해 주세요.');
  };
  const onReturn = () => {
    if (document.visibilityState !== 'visible') return;
    void clear();
    window.addEventListener('click', clear, { capture: true, signal });
    window.addEventListener('keydown', clear, { capture: true, signal });
  };
  window.addEventListener('focus', onReturn, { signal });
  document.addEventListener('visibilitychange', onReturn, { signal });
};

export const clearCopiedSentenceThen = (leave: () => void) => {
  if (!watcher) return leave();
  let hasLeft = false;
  const leaveOnce = () => {
    if (hasLeft) return;
    hasLeft = true;
    leave();
  };
  setTimeout(leaveOnce, EXIT_WAIT_MS);
  void clearCopiedSentence().then(leaveOnce, leaveOnce);
};
