'use client';

import { useCallback, useEffect, useRef, useState } from 'react';

import { streamChat } from '@/apis/chat/chat';
import { MAKE_PREP, PREP_OFFER, REPLY_TIMEOUT_MS, TALK_MORE } from '@/constants/chat';
import { ENV } from '@/constants/env';
import { mockStreamChat } from '@/mocks/mockChat';
import { useSessionStore } from '@/stores/sessionStore';
import type { TChatMessage } from '@/types/chat/TChat';
import { answerLocally } from '@/utils/chat/answerLocally';
import { makeChatRequest } from '@/utils/chat/makeChatRequest';
import { makeChatTurn } from '@/utils/chat/makeChatTurn';
import { showEmergency } from '@/utils/chat/showEmergency';
import { detectCrisis } from '@/utils/safety/detectCrisis';
import { wait } from '@/utils/wait';

const openStream = ENV.USE_MOCK ? mockStreamChat : streamChat;
const PREP_OFFER_DELAY_MS = 900;

export default function useChat() {
  const [isReplying, setIsReplying] = useState(false);
  const controllerRef = useRef<AbortController | null>(null);

  useEffect(() => () => controllerRef.current?.abort(), []);

  const stop = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    setIsReplying(false);
  }, []);

  const ask = useCallback(async (text: string, previous: TChatMessage[]) => {
    const controller = new AbortController();
    const { signal } = controller;
    controllerRef.current?.abort();
    controllerRef.current = controller;
    setIsReplying(true);

    const turn = makeChatTurn();
    const timer = setTimeout(() => {
      turn.fail();
      controller.abort();
    }, REPLY_TIMEOUT_MS);
    try {
      for await (const event of openStream(makeChatRequest(text, previous), signal)) {
        if (signal.aborted) return;
        turn.receive(event);
      }
      clearTimeout(timer);
      if (!turn.isDone()) throw new Error('stream ended early');
      if (turn.shouldOfferPrep()) {
        await wait(PREP_OFFER_DELAY_MS, signal);
        useSessionStore
          .getState()
          .addMessage({ role: 'assistant', text: PREP_OFFER, quickReplies: [MAKE_PREP, TALK_MORE] });
      }
    } catch {
      if (!signal.aborted) turn.fail();
    } finally {
      clearTimeout(timer);
      if (controllerRef.current === controller) {
        controllerRef.current = null;
        setIsReplying(false);
      }
    }
  }, []);

  const send = useCallback(
    (text: string) => {
      const { messages, addMessage } = useSessionStore.getState();
      addMessage({ role: 'user', text });

      const crisisKind = detectCrisis(text);
      if (crisisKind) {
        stop();
        showEmergency(crisisKind);
        return;
      }
      if (answerLocally(text)) {
        stop();
        return;
      }
      void ask(text, messages);
    },
    [ask, stop],
  );

  const retry = useCallback(() => {
    const { messages } = useSessionStore.getState();
    const index = messages.findLastIndex((item) => item.role === 'user');
    if (index >= 0) void ask(messages[index].text, messages.slice(0, index));
  }, [ask]);

  return { isReplying, send, retry };
}
